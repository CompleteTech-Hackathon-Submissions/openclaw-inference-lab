"""Operator boundary. The private sandbox and trusted mounts are external prerequisites."""

import os
from pathlib import Path
import re
import stat
import sys

from .. import Refused, require

DIRECTORIES = ('/run/opengl-driver/lib', '/usr/lib/x86_64-linux-gnu', '/usr/lib64',
               '/lib/x86_64-linux-gnu', '/lib64', '/usr/lib')
ROOTS = tuple(map(Path, ('/run/opengl-driver/lib', '/nix/store', '/usr/lib',
                         '/usr/lib64', '/lib/x86_64-linux-gnu', '/lib64')))


def check_process():
    require(sys.version_info >= (3, 11) and sys.platform == 'linux' and
            sys.maxsize == 2**63 - 1 and os.uname().machine == 'x86_64', 'unsupported_host')
    uid = os.getuid()
    require(uid not in (0, 65534) and os.getresuid() == (uid,) * 3, 'nonroot_required')
    require(sys.flags.ignore_environment and sys.flags.no_site and sys.flags.no_user_site,
            'isolated_python_required')
    require(os.environ.get('CUDA_CACHE_DISABLE') == '1' and
            set(os.environ) <= {'CUDA_CACHE_DISABLE', 'LC_CTYPE', 'LANG', 'LC_ALL'},
            'clean_environment_required')
    try:
        net = Path('/proc/net/dev').read_bytes().splitlines()[2:]
        require(len(net) == 1 and net[0].split(b':', 1)[0].strip() == b'lo',
                'disconnected_process_required')
        require(len(os.listdir('/proc/self/task')) == 1, 'private_process_required')
    except OSError:
        raise Refused('isolation_unknown') from None


def _trusted(path):
    require(any(path.is_relative_to(root) for root in ROOTS) and
            re.fullmatch(r'libcuda\.so(?:\.[0-9]+)+', path.name), 'untrusted_driver')
    # Load the checked canonical path, not the symlink. No writable ancestors.
    for node in (path, *path.parents):
        info = node.lstat()
        kind = stat.S_ISREG if node == path else stat.S_ISDIR
        require(kind(info.st_mode), 'untrusted_driver')
        readonly = bool(os.statvfs(node).f_flag & os.ST_RDONLY)
        # A private user namespace can show system owners as overflow UID.
        # Only accept that view on operator-mounted read-only system trees.
        require(info.st_uid == 0 or (info.st_uid == 65534 and readonly), 'untrusted_driver')
        require(not (info.st_mode & 0o022) or (node != path and readonly), 'untrusted_driver')
    return str(path)


def driver_path():
    for directory in DIRECTORIES:
        try:
            target = (Path(directory) / 'libcuda.so.1').resolve(strict=True)
        except FileNotFoundError:
            continue
        except (OSError, RuntimeError):
            raise Refused('driver_path_unknown') from None
        try:
            return _trusted(target)
        except OSError:
            raise Refused('driver_trust_unknown') from None
    raise Refused('driver_missing')
