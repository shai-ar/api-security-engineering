from math import isfinite
from threading import Lock


def authorize(tenant,subject,scopes,record,action):
    if (type(tenant) is not str or not tenant.strip()
            or type(subject) is not str or not subject.strip()
            or type(action) is not str or action not in {"read","write"}
            or type(scopes) not in (set, frozenset, list, tuple)
            or any(type(scope) is not str or not scope.strip() for scope in scopes)
            or type(record) is not dict):
        return False
    return (action in scopes and record.get("tenant") == tenant
            and record.get("owner") == subject)


def finite_number(value):
    if type(value) not in (int, float):
        return False
    try:
        return isfinite(value)
    except OverflowError:
        return False


class Bucket:
    def __init__(self, capacity, rate, clock):
        if not finite_number(capacity) or not finite_number(rate) or capacity < 1 or rate <= 0:
            raise ValueError("invalid limits")
        self.capacity = capacity
        self.rate = rate
        self.clock = clock
        self.tokens = capacity
        self.last = clock()
        if not finite_number(self.last):
            raise ValueError("invalid clock")
        self._lock = Lock()

    def allow(self):
        with self._lock:
            sample = self.clock()
            if not finite_number(sample):
                raise ValueError("invalid clock")
            now = max(self.last, sample)
            self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.rate)
            self.last = now
            if self.tokens < 1:
                return False
            self.tokens -= 1
            return True
