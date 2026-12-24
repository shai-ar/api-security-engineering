"""Synthetic HTTP boundary; identity is supplied by trusted middleware."""
from dataclasses import dataclass
import json
import re
from policy import authorize

@dataclass(frozen=True)
class Identity:
    tenant: str
    subject: str
    scopes: frozenset[str]

def valid_identity(identity):
    return (type(identity) is Identity and type(identity.tenant) is str
            and bool(identity.tenant.strip()) and type(identity.subject) is str
            and bool(identity.subject.strip()) and type(identity.scopes) is frozenset
            and all(type(scope) is str and bool(scope.strip()) for scope in identity.scopes))


def handle(method, record_id, identity, records, bucket):
    def reply(status, payload):
        return status, {'Content-Type': 'application/json', 'Cache-Control': 'no-store'}, json.dumps(payload)
    if not valid_identity(identity):
        return reply(401, {'error': 'authentication required'})
    if method != 'GET':
        return reply(405, {'error': 'method not allowed'})
    if type(record_id) is not str or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", record_id):
        return reply(400, {'error': 'invalid identifier'})
    try:
        if not bucket.allow():
            return reply(429, {'error': 'rate limit exceeded'})
        record = records.get((identity.tenant, record_id))
        if record is None or not authorize(identity.tenant, identity.subject, identity.scopes, record, 'read'):
            return reply(404, {'error': 'not found'})
        return reply(200, {'id': record_id})
    except Exception:
        return reply(503, {'error': 'service unavailable'})
