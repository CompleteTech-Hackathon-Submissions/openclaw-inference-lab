"""Wire contract shared by the guarded tool client and the disposable broker."""

from . import require
from .native import validate

HOST = "device-lab.test"
LOOPBACK = "127.0.0.1"
COMMAND = "device-lab-v1"
METHODS = {"status": "POST", "restore": "POST", "baseline": "PUT",
           "trial": "PUT", "keep": "PUT", "job": "PUT"}
MODES = ("recover", "tune")


def route(request):
    action, _ = validate(request)
    return METHODS[action], "/v1/" + action


def check_route(method, path, request):
    require((method, path) == route(request), "method/path does not match action")


def policy(mode):
    require(mode in MODES, "unknown policy")
    rules = [{"allow": {"method": method, "path": "/v1/" + name}}
             for name, method in METHODS.items() if mode == "tune" or name in ("status", "restore")]
    endpoint = {"host": HOST, "port": 443, "protocol": "rest", "enforcement": "enforce",
                "rules": rules}
    return {"version": 1, "network_policies": {"lab": {"name": "lab", "endpoints": [endpoint]}}}
