"""Read the private boot journal, never GuestLab.act('status') which can reconcile."""

import re
from statistics import median

from . import digest, encode, grants, guest, require


def _check(snapshot, steps):
    boots = snapshot['boots']
    require(len(boots) == len(steps), 'unexpected boot history')
    crc = guest._expected_crc()
    challenges = set()
    medians = {}
    for boot, step in zip(boots, steps, strict=True):
        role = 'candidate' if step == 'trial' else 'control'
        challenge = boot['challenge_sha256']
        pipe = boot['pipe']
        samples = pipe['samples']
        require(set(boot) == {'step', 'kernel', 'challenge_sha256', 'result', 'observed_release',
                              'wall_ms', 'vm.swappiness', 'pipe'}
                and type(boot['wall_ms']) is int and boot['wall_ms'] >= 0
                and boot['step'] == step and boot['kernel'] == role and boot['result'] == 'verified'
                and boot['observed_release'] == snapshot['pins'][role]['release']
                and re.fullmatch('[0-9a-f]{64}', challenge) and challenge not in challenges
                and encode(boot['vm.swappiness']) == encode(dict(before=60, after=10, restored=60))
                and set(pipe) == {'bytes_per_sample', 'unit', 'crc32', 'samples'}
                and pipe['crc32'] == crc and pipe['unit'] == 'ns'
                and grants.integer(pipe['bytes_per_sample'], 4194304, 4194304)
                and type(samples) is list and len(samples) == 7
                and all(type(n) is int and n > 0 for n in samples)
                and sum(samples) < guest.SECONDS * 10**9, 'unverified guest boot')
        challenges.add(challenge)
        medians[step] = median(samples)
    return medians


def baseline(home):
    before = guest.snapshot(home)
    _check(before, ('baseline',))
    return before


def launch(home, before):
    # Bind the returned verdict to the journal without duplicating pins or challenges.
    return digest(guest.GuestLab(home, expected_baseline=before).act('trial'))


def verify(home, original, evidence):
    after = guest.snapshot(home)
    medians = _check(after, ('baseline', 'trial', 'inverse'))
    expected = dict(ok=True, outcome='trial_verified', baseline_verified=True,
                    recovery_required=False, remaining_boots=guest.LIMIT - 3, **after)
    require(original == digest(dict(pins=after['pins'], boots=after['boots'][:1]))
            and evidence == digest(expected), 'guest report mismatch')
    return dict(decision='trial_verified', pipe_median_ns=medians)
