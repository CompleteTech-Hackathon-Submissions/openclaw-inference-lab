"""Scripted, model-free tour of the local CPU inference study.

Not an agent run: the order of steps here is fixed. In the real workflow
OpenClaw picks each step. Every number printed is measured on this machine.
Usage, from the checkout: python3 -B tools/try_local.py
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOAL = 15


def main():
    with tempfile.TemporaryDirectory(prefix='inference-lab-') as home:
        def lab(*args):
            done = subprocess.run([sys.executable, '-B', '-m', 'inference_lab.inference', '--lab', home, *args],
                                  cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=60)
            if done.returncode:
                raise SystemExit(f'{args[0]} refused: {done.stdout.strip()}')
            return json.loads(done.stdout)

        def compare(action, run, choice):
            view = lab(action, '--run', run, '--choice', choice)
            d = view['decisions'][-1]
            failed = [name for name, ok in d['checks'].items() if not ok]
            print(f"{action:<9}{choice:<8}{d['paired_median_bp'] / 100:6.2f}% median paired reduction · "
                  f"{sum(d['wins'].values())}/16 pairs clear {GOAL}% · {d['outcome']}"
                  + (f" · failed: {', '.join(failed)}" if failed else ' · all gates passed'))
            return view

        print('Scripted tour. No model, network or OpenShell. Synthetic meter readings.\n')
        view = lab('baseline', '--seed', '32', '--min-pct', str(GOAL))
        first, run = view['decisions'][-1], view['spec']['run']
        print(f"baseline dense   {first['median_ns'] / 1e6:.3f} ms per batch · {first['outcome']}")
        if not view['state']['offers']:
            print('This machine is too noisy right now, so the lab offers no trial. Try again when it is idle.')
            return
        for choice in ('packed', 'pooled'):
            view = compare('trial', run, choice)
            if choice in view['state']['eligible']:
                view = compare('keep', run, choice)
                break
        profile = view['state']['incumbent']
        job = lab('job', '--run', run)['decisions'][-1]
        print(f"job      {profile:<8}{job['correct']}/{job['digits']} digits correct")
        view = lab('restore', '--run', run)
        state = view['state']
        if not state['original'] == state['active'] == state['verified'] == view['live']['verified']:
            raise SystemExit('restore could not be verified')
        print(f"restore  {state['incumbent']:<8}original setting verified")


if __name__ == '__main__':
    main()
