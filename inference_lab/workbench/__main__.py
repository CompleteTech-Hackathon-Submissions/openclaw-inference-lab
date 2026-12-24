"""Operator CLI: private inspection JSON on stdin, public-field artifacts in an empty private folder."""

import argparse
import os
import stat
import sys

from .. import Refused, encode, require
from ..grants import strict_json
from ..inference import ledger
from . import page, study, text

MAX_REPORT = 2**20


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Refused('invalid arguments; see --help')  # never echo paths or raw input


def build(raw):
    """Bytes in, {file name: bytes} out. Nothing is projected before the journal replays."""
    require(0 < len(raw) <= MAX_REPORT, 'missing or oversized report')
    report = strict_json(raw)
    ledger.replay(report)
    view = study.project(report)
    table = text.csv_pairs(view)
    files = {'index.html': page.render(view, table), 'field-report.md': text.field_report(view),
             'matched-pairs.csv': table, 'results.svg': page.results_svg(view)}
    return {name: body.encode('utf-8') for name, body in files.items()}


def write_new(folder, files):
    """Exclusive creation through one directory handle. Refuse anything that could be replaced."""
    handle = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        info = os.fstat(handle)
        require(info.st_uid == os.getuid() and stat.S_IMODE(info.st_mode) == 0o700,
                'output must be an owned mode 0700 folder')
        require(not os.listdir(handle), 'output folder must be empty')
        made = []
        try:
            for name, body in files.items():
                fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600,
                             dir_fd=handle)
                made.append(name)
                with os.fdopen(fd, 'wb') as out:
                    out.write(body)
        except BaseException:
            for name in made:  # only files this call created
                os.unlink(name, dir_fd=handle)
            raise
    finally:
        os.close(handle)


def run(argv, stdin):
    parser = Parser(prog='python3 -m inference_lab.workbench', allow_abbrev=False,
                    description='Render a replayed inference inspection report, offline.')
    parser.add_argument('--out', required=True, help='existing, empty, owned, mode 0700 folder')
    require(sum(a.partition('=')[0] == '--out' for a in argv) <= 1, 'duplicate flag')
    args = parser.parse_args(argv)
    files = build(stdin.read(MAX_REPORT + 1))
    write_new(args.out, files)
    return dict(replayed=True, written=sorted(files))


def main():
    try:
        print(encode(run(sys.argv[1:], sys.stdin.buffer)))
        return 0
    except KeyboardInterrupt:
        message, code = 'interrupted', 130
    except Refused as exc:
        message, code = str(exc), 2
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, RuntimeError,
            ArithmeticError):
        message, code = 'input or output failure; no report was accepted', 1
    print(encode({'error': message}), file=sys.stderr)
    return code


if __name__ == '__main__':
    sys.exit(main())
