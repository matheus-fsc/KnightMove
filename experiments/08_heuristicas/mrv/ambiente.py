"""ambiente.py — registro do ambiente de execução para os JSONs de data/."""

import os
import platform
import subprocess
import sys


def _cpu():
    try:
        with open('/proc/cpuinfo') as f:
            for linha in f:
                if linha.startswith('model name'):
                    return linha.split(':', 1)[1].strip()
    except OSError:
        pass
    return platform.processor()


def _commit():
    try:
        return subprocess.check_output(
            ['git', 'rev-parse', '--short', 'HEAD'], text=True,
            cwd=os.path.dirname(os.path.abspath(__file__))).strip()
    except Exception:
        return None


def ambiente():
    import numpy
    d = {
        'cpu': _cpu(),
        'nucleos_logicos': os.cpu_count(),
        'afinidade': sorted(os.sched_getaffinity(0)),
        'python': sys.version.split()[0],
        'numpy': numpy.__version__,
        'kernel': platform.release(),
        'commit': _commit(),
    }
    for nome in ('numba', 'z3'):
        try:
            m = __import__(nome)
            d[nome] = (m.get_version_string() if nome == 'z3'
                       else m.__version__)
        except ImportError:
            d[nome] = None
    return d
