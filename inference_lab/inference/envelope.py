"""Read a small, allowlisted execution envelope. Never load a driver or open a device."""

import os
from pathlib import Path
import re
import stat
import sys

from .. import require
from . import fields, integer

try:
    import resource
except ImportError:
    resource = None

SYSTEMS = ('linux', 'darwin', 'win32', 'other')
ARCHES = ('x86_64', 'aarch64', 'arm64', 'armv7l', 'i686', 'ppc64le', 'riscv64', 's390x', 'other')
LIMITS = ('finite', 'max', 'partial', 'unknown')
MAX = 2**63 - 1


def read_text(path, limit=128):
    try:
        with path.open('rb') as source:
            data = source.read(limit + 1)
        return data.decode('ascii').strip() if len(data) <= limit else None
    except (OSError, UnicodeError):
        return None


def hierarchy():
    """Only the conventional v2 mount and visible ancestors. Never follow '..'."""
    text = read_text(Path('/proc/self/cgroup'), 4096) or ''
    for line in text.splitlines():
        if line.startswith('0::/'):
            parts = line[4:].split('/') if line[4:] else []
            if len(parts) > 24 or any(p in ('.', '..') or not re.fullmatch(r'[\w.:@-]+', p)
                                     for p in parts):
                return []
            root = Path('/sys/fs/cgroup')
            return [root.joinpath(*parts[:i]) for i in range(len(parts) + 1)]
    return []


def ceiling(dirs, name):
    values, seen = [], 0
    for folder in dirs:
        words = (read_text(folder / name) or '').split()
        cpu = name == 'cpu.max'
        if len(words) != (2 if cpu else 1):
            continue
        if cpu and not (words[1].isdecimal() and 0 < int(words[1]) <= MAX):
            continue
        if words[0] != 'max':
            if not words[0].isdecimal():
                continue
            value = int(words[0])
            if cpu:
                period = int(words[1])
                value = (1000 * value + period - 1) // period
            if not int(cpu) <= value <= MAX:
                continue
            values.append(value)
        seen += 1
    status = 'unknown' if not seen else 'partial' if seen < len(dirs) else 'finite' if values else 'max'
    return min(values, default=None), status


def display_evidence():
    # A display-class PCI function (including a virtual one) is not a compute test.
    displays = bound = 0
    try:
        with os.scandir('/sys/bus/pci/devices') as entries:
            for n, entry in enumerate(entries):
                if n >= 256:
                    return None, None
                device = Path(entry.path)
                code = read_text(device / 'class')
                if not code or not re.fullmatch('0x[0-9a-fA-F]{6}', code):
                    return None, None
                if code.startswith('0x03'):
                    displays += 1
                    bound += (device / 'driver').is_symlink()
        return displays, bound
    except OSError:
        return None, None


def render_nodes():
    try:
        with os.scandir('/dev/dri') as entries:
            count = 0
            for n, entry in enumerate(entries):
                if n >= 256:
                    return None
                if re.fullmatch('renderD[0-9]+', entry.name):
                    count += stat.S_ISCHR(entry.stat(follow_symlinks=False).st_mode)
        return count
    except OSError:
        return None


def affinity():
    try:
        return frozenset(os.sched_getaffinity(0)) or None
    except (AttributeError, OSError, NotImplementedError):
        return None


def address_limit():
    try:
        limit, _ = resource.getrlimit(resource.RLIMIT_AS)
        return limit if 0 <= limit <= MAX and limit != resource.RLIM_INFINITY else None
    except (AttributeError, OSError, ValueError):
        return None


def capture():
    system = sys.platform if sys.platform in SYSTEMS else 'other'
    series = None
    try:
        info = os.uname()
        arch = info.machine.lower()
        match = re.match(r'^([0-9]{1,3})\.([0-9]{1,3})(?:\D|$)', getattr(info, 'release', ''))
        if match and system == 'linux':
            series = list(map(int, match.groups()))
    except (AttributeError, OSError):
        arch = 'other'
    linux = system == 'linux'
    mask = affinity() if linux else None
    dirs = hierarchy() if linux else []
    quota, cpu_status = ceiling(dirs, 'cpu.max')
    memory, mem_status = ceiling(dirs, 'memory.max')
    display, bound = display_evidence() if linux else (None, None)
    cores = len(mask) if mask else None
    upper = min((n for n in (quota, cores and cores * 1000) if n is not None), default=None)
    runtime = sys.implementation.name
    env = dict(os=system, arch=arch if arch in ARCHES else 'other', python=list(sys.version_info[:3]),
               kernel_series=series, runtime=runtime if runtime in ('cpython', 'pypy') else 'other',
               logical_cpus=os.cpu_count(), affinity_cpus=cores, quota_mcpu=quota, cpu_v2=cpu_status,
               cpu_upper_mcpu=upper, memory_max_bytes=memory, memory_v2=mem_status,
               address_limit_bytes=address_limit(), display_pci=display, display_driver_links=bound,
               drm_render_nodes=render_nodes() if linux else None,
               pin_conditional=bool(mask and cores > 1 and hasattr(os, 'sched_setaffinity')),
               gpu_compute='disabled_no_backend', driver_changes='forbidden',
               kernel_changes='forbidden', energy_j=None, temperature_c=None)
    validate(env)
    return env, mask  # CPU numbers remain private, never serialized into a report.


def validate(env):
    counts = ('logical_cpus', 'affinity_cpus', 'quota_mcpu', 'cpu_upper_mcpu', 'memory_max_bytes',
              'address_limit_bytes', 'display_pci', 'display_driver_links', 'drm_render_nodes')
    fields(env, *counts, 'os', 'arch', 'python', 'kernel_series', 'runtime', 'cpu_v2', 'memory_v2', 'pin_conditional',
           'gpu_compute', 'driver_changes', 'kernel_changes', 'energy_j', 'temperature_c')
    series = env['kernel_series']
    require(series is None or (type(series) is list and len(series) == 2
                               and all(integer(i, 0, 999) for i in series)), 'invalid kernel series')
    require(env['os'] in SYSTEMS and env['arch'] in ARCHES and type(env['python']) is list
            and env['runtime'] in ('cpython', 'pypy', 'other')
            and len(env['python']) == 3 and all(integer(i, 0, 999) for i in env['python'])
            and all(env[k] is None or integer(env[k], 0, MAX) for k in counts)
            and env['cpu_v2'] in LIMITS and env['memory_v2'] in LIMITS
            and type(env['pin_conditional']) is bool
            and (not env['pin_conditional'] or (env['os'] == 'linux' and (env['affinity_cpus'] or 0) > 1))
            and env['gpu_compute'] == 'disabled_no_backend' and env['energy_j'] is None
            and env['temperature_c'] is None and env['driver_changes'] == env['kernel_changes'] == 'forbidden',
            'invalid envelope')
    display, bound = env['display_pci'], env['display_driver_links']
    require((display is None and bound is None) or
            (integer(display, 0, 256) and integer(bound, 0, display)), 'invalid display evidence')
    cores = env['affinity_cpus']
    upper = min((n for n in (env['quota_mcpu'], cores and cores * 1000) if n is not None), default=None)
    require(upper == env['cpu_upper_mcpu'], 'inconsistent CPU bound')
    for status, value in [('cpu_v2', 'quota_mcpu'), ('memory_v2', 'memory_max_bytes')]:
        require(env[status] == 'partial' or (env[status] == 'finite') == (env[value] is not None),
                'inconsistent visible limit')
