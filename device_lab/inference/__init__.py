"""Local, synthetic inference study. Not a native tool or a remote lane."""

from .. import require


def integer(value, low, high):
    return type(value) is int and low <= value <= high


def fields(obj, *names):
    require(type(obj) is dict and set(obj) == set(names), "invalid evidence fields")
