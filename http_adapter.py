"""Synthetic HTTP boundary; identity is supplied by trusted middleware."""
from dataclasses import dataclass
import json
from policy import authorize

@dataclass(frozen=True)
class Identity:
    tenant: str
    subject: str
    scopes: frozenset[str]

def handle(method, record_id, identity, records, bucket):
    def reply(status, payload):
        return status, {'Content-Type': 'application/json', 'Cache-Control': 'no-store'}, json.dumps(payload)
    if identity is None:
        return reply(401, {'error': 'authentication required'})
    if method != 'GET':
        return reply(405, {'error': 'method not allowed'})
    if not isinstance(record_id, str) or not 1 <= len(record_id) <= 128:
        return reply(400, {'error': 'invalid identifier'})
    try:
        if not bucket.allow():
            return reply(429, {'error': 'rate limit exceeded'})
        record = records.get((identity.tenant, record_id))
        if record is None or not authorize(identity.tenant, identity.subject, identity.scopes, record, 'read'):
            return reply(404, {'error': 'not found'})
        return reply(200, {'id': record_id})
    except (ValueError, TypeError, RuntimeError):
        return reply(503, {'error': 'service unavailable'})
