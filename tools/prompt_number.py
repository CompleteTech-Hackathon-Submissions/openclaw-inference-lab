"""Validate this project's prompt headings and print the next ID without writing it."""

from pathlib import Path


def next_number(ledger: str) -> str:
    headings = [line for line in ledger.splitlines() if line.startswith('## OC-')]
    if not headings:
        raise ValueError('no numbered requests')
    for position, heading in enumerate(headings, 1):
        expected = f'OC-{position:03d}'
        if not heading.startswith(f'## {expected} · '):
            raise ValueError(f'expected {expected}, found {heading.split()[1]}')
    return f'OC-{len(headings) + 1:03d}'


if __name__ == '__main__':
    path = Path(__file__).resolve().parents[1] / 'PROMPTS.md'
    try:
        print(next_number(path.read_text(encoding='utf-8')))
    except (OSError, ValueError) as error:
        raise SystemExit(f'PROMPTS.md: {error}') from None
