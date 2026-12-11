"""Local WSGI reference. Identity must be injected by trusted middleware."""
import re
from http_adapter import handle, Identity
from http import HTTPStatus

def application(records, bucket):
    def app(environ, start_response):
        path = environ.get('PATH_INFO', '')
        match = re.fullmatch(r'/records/([A-Za-z0-9_-]{1,128})', path)
        identity = environ.get('lab.identity')
        status, headers, body = handle(environ.get('REQUEST_METHOD'), match.group(1) if match else '', identity if isinstance(identity, Identity) else None, records, bucket)
        if status == 405:
            headers['Allow'] = 'GET'
        payload = body.encode('utf-8')
        headers['Content-Length'] = str(len(payload))
        start_response(f'{status} {HTTPStatus(status).phrase}', list(headers.items()))
        return [payload]
    return app
