"""No file, stdin, device, code or tuning parameters."""

import sys

from .. import encode
from . import run


def main(argv):
    if argv in ([], ['--inspect']):
        result = run()
    elif argv == ['--run-private-disconnected']:
        result = run(private_disconnected=True)
    else:
        result = run(private_disconnected=None)
    print(encode(result))
    return 0 if result['status'] in ('inspection', 'complete') else 2


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
