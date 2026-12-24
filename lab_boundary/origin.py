"""Fixed CONNECT terminator, never a general forward proxy. Linux, same verifier UID."""

import asyncio
from pathlib import Path
import re
import ssl

from inference_lab import encode, grants, require
from inference_lab.boundary import HOST, LOOPBACK, check_route


def supervisor_peer(pid, remote, local):
    # Match this TCP connection's client-side socket to the actual child process.
    # No trust in a header, a source IP alone, or an agent-supplied PID.
    if not pid or remote[0] != LOOPBACK or local[0] != LOOPBACK:
        return False
    src, dst = (f'0100007F:{pair[1]:04X}' for pair in (remote, local))
    proc = Path('/proc') / str(pid)
    for line in (proc / 'net/tcp').read_text().splitlines()[1:]:
        fields = line.split()
        if fields[1:4] == [src, dst, '01']:
            socket = 'socket:[' + fields[9] + ']'
            for fd in (proc / 'fd').iterdir():
                try:
                    if str(fd.readlink()) == socket:
                        return True
                except FileNotFoundError:
                    continue
    return False


async def headers(reader):
    raw = await reader.readuntil(b'\r\n\r\n')
    lines = raw[:-4].decode('ascii').split('\r\n')
    method, path, version = lines[0].split(' ')
    require(version in ('HTTP/1.1', 'HTTP/1.0'), 'bad HTTP version')
    fields = {}
    for line in lines[1:]:
        key, sep, value = line.partition(':')
        key = key.lower()
        require(sep and key not in fields and re.fullmatch('[a-z0-9_-]+', key), 'ambiguous headers')
        fields[key] = value.strip()
    return method, path, fields


async def reply(writer, code, payload=None):
    raw = encode(payload or {}).encode()
    writer.write((f'HTTP/1.1 {code} Lab\r\nContent-Type: application/json\r\n'
                  f'Content-Length: {len(raw)}\r\nConnection: close\r\n\r\n').encode() + raw)
    await writer.drain()


class Broker:
    def __init__(self, directory, target):
        self.context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.context.load_cert_chain(directory / 'origin.pem', directory / 'origin.key')
        self.context.set_alpn_protocols(['http/1.1'])
        self.target = target
        self.proxy = None
        self.session = None
        self.mode = None
        self.http = []
        self.forwards = 0
        self.seen = set()
        self.peer_refusals = 0

    async def start(self):
        self.server = await asyncio.start_server(self.handle, LOOPBACK, 0, limit=16384)
        return self.server.sockets[0].getsockname()[1]

    async def handle(self, reader, writer):
        tls = False
        try:
            async with asyncio.timeout(51):
                method, addr, _ = await headers(reader)
                require((method, addr) == ('CONNECT', HOST + ':443'), 'wrong authority')
                proxy = self.proxy
                if (not proxy or proxy.returncode is not None or not supervisor_peer(
                        proxy.pid, writer.get_extra_info('peername'), writer.get_extra_info('sockname'))):
                    self.peer_refusals += 1
                    await reply(writer, 407)
                    return
                writer.write(b'HTTP/1.1 200 Connection Established\r\n\r\n')
                await writer.start_tls(self.context, ssl_handshake_timeout=5)
                tls = True
                method, path, fields = await headers(reader)
                self.http.append((method, path))  # before routing; a proxy denial must not appear here
                require(fields.get('host') in (HOST, HOST + ':443') and 'transfer-encoding' not in fields,
                        'wrong host or framing')
                size = int(fields.get('content-length', '0'))
                require(0 < size <= 4096, 'invalid size')
                envelope = grants.strict_json(await reader.readexactly(size))
                require(set(envelope) == {'request', 'nonce', 'session'}, 'bad envelope')
                request, nonce = envelope['request'], envelope['nonce']
                check_route(method, path, request)
                require(proxy is self.proxy and proxy.returncode is None
                        and envelope['session'] == self.session and self.session, 'stale supervisor')
                require(re.fullmatch('[0-9a-f]{32}', nonce) and nonce not in self.seen, 'nonce replay')
                # Before arming, a positive policy probe stops here, never at SSH.
                if self.mode is None:
                    await reply(writer, 428)
                    return
                # Second guard, deliberately NOT a 403. It cannot pass a proxy denial test.
                require(self.mode == 'tune' or request['action'] in ('status', 'restore'), 'mode mismatch')
                self.seen.add(nonce)
                self.forwards += 1
                result = await self.target.call(request)
                await reply(writer, 200, {'target': self.target.identity, 'nonce': nonce,
                                          'session': envelope['session'], 'result': result})
        except Exception:
            if tls and not writer.is_closing():
                try:
                    await reply(writer, 409)
                except OSError:
                    pass
        finally:
            writer.close()

    async def close(self):
        self.server.close()
        await self.server.wait_closed()
