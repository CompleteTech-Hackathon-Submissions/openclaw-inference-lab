"""Guarded tool entry. No local dispatch, SSH material, proxy discovery or redirects."""

import http.client
import os
from pathlib import Path
import re
import secrets
import ssl
import sys

sys.path.append(str(Path(__file__).resolve().parent))
from inference_lab import Refused, encode, grants, require
from inference_lab.boundary import HOST, LOOPBACK, MODES, route


def invoke(request):
    method, path = route(request)
    name = Path(os.environ["INFERENCE_LAB_BOUNDARY"])
    grants.directory(name.parent)
    config = grants.strict_json(grants.read_fixed(name, 16384))
    require(set(config) == {"port", "ca", "session", "target", "mode"}
            and grants.integer(config["port"], 1024, 65535) and config["mode"] in MODES
            and re.fullmatch("[a-f0-9]{32}", config["session"])
            and re.fullmatch("[a-f0-9]{64}", config["target"]), "invalid boundary descriptor")
    conn = tunnel(config, 49)
    nonce = secrets.token_hex(16)
    envelope = {"session": config["session"], "nonce": nonce, "request": request}
    try:
        conn.request(method, path, encode(envelope).encode(),
                     {"Content-Type": "application/json", "Connection": "close"})
        response = conn.getresponse()
        if response.status == 403:
            return {"error": "guarded HTTP request denied", "http_status": 403}
        require(response.status == 200, "guarded route failed; inspect status")
        raw = response.read(120001)
        require(len(raw) <= 120000, "oversized guarded response")
        reply = grants.strict_json(raw)
        require(reply["nonce"] == nonce and reply["target"] == config["target"]
                and reply["session"] == config["session"] and type(reply["result"]) is dict,
                "unbound guarded reply")
        if request["lane"] in ("inference", "systems"):
            # Verify the same three bindings, but don't expose transport identities to the agent.
            return {**reply["result"], "boundary": {"mode": config["mode"], "bound": True}}
        return {**reply["result"], "boundary": {"mode": config["mode"], "target": reply["target"],
                                                  "request_id": nonce}}
    finally:
        conn.close()


def tunnel(config, timeout):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.load_verify_locations(cadata=config["ca"])  # only this supervisor's CA
    ctx.set_alpn_protocols(["http/1.1"])
    conn = http.client.HTTPSConnection(LOOPBACK, config["port"], context=ctx, timeout=timeout)
    conn.set_tunnel(HOST, 443, headers={"Host": HOST + ":443"})
    return conn


if __name__ == "__main__":
    try:
        require(os.getuid() != 0 and os.geteuid() == os.getuid(), "requires non-root")
        raw = sys.stdin.buffer.read(2049)
        require(0 < len(raw) <= 2048, "invalid message size")
        result = invoke(grants.strict_json(raw))
    except (OSError, Refused, KeyError, TypeError, ValueError, http.client.HTTPException):
        result = {"error": "Guarded route unavailable or unverified. No fallback; inspect status."}
    print(encode(result))
    sys.exit(2 if "error" in result else 0)
