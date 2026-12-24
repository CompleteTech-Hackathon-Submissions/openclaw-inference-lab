"""Local operator CLI. No shell, device credentials, user programs or arbitrary input files."""

import argparse
import signal
import sqlite3
import sys

from .. import Refused, encode, require
from . import envelope, ledger


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Refused('invalid arguments; see --help')  # never echo paths or raw input


def run(argv, stdin):
    parser = Parser(prog='python3 -m inference_lab.inference', allow_abbrev=False,
                    argument_default=argparse.SUPPRESS)
    parser.add_argument('action', choices=('probe', 'baseline', 'inspect', 'trial', 'keep',
                                           'job', 'restore', 'replay'))
    parser.add_argument('--lab', help='operator-owned private 0700 study directory')
    parser.add_argument('--seed', type=int, help='baseline: unsigned 32-bit order seed')
    parser.add_argument('--min-pct', type=int, help='baseline: reduction goal 5..80')
    parser.add_argument('--run', help='trial, keep, job, restore: current run from spec')
    parser.add_argument('--choice', help='trial or keep: exact offered profile')
    flags = [arg.partition('=')[0] for arg in argv if arg.startswith('--')]
    require(len(flags) == len(set(flags)), 'duplicate flag')
    request = vars(parser.parse_args(argv))
    action = request['action']
    if action in ('probe', 'replay'):
        require(len(request) == 1, 'unexpected flags')
        if action == 'probe':
            return envelope.capture()[0]
        from ..grants import strict_json
        raw = stdin.read(2**20 + 1)
        require(0 < len(raw) <= 2**20, 'missing or oversized report')
        return ledger.replay(strict_json(raw))
    require(sys.platform == 'linux' and sys.version_info >= (3, 11), 'requires Linux and Python 3.11+')
    require(request.get('lab'), 'missing lab directory')
    from .lab import dispatch
    return dispatch(request.pop('lab'), request)


def interrupted(_signal, _frame):
    raise KeyboardInterrupt


def main():
    for sig in (signal.SIGINT, signal.SIGTERM, getattr(signal, 'SIGHUP', None)):
        if sig is not None:
            signal.signal(sig, interrupted)
    try:
        print(encode(run(sys.argv[1:], sys.stdin.buffer)))
        return 0
    except KeyboardInterrupt:
        message, code = 'interrupted; inspect before proceeding', 130
    except Refused as exc:
        message, code = str(exc), 2
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError, RuntimeError, OverflowError):
        message, code = 'input, measurement or storage failure; inspect before proceeding', 1
    print(encode({'error': message}), file=sys.stderr)
    return code


if __name__ == '__main__':
    sys.exit(main())
