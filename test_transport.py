import unittest
from threading import Thread
from http.client import HTTPConnection
from wsgiref.simple_server import make_server
from transport import application
from http_adapter import Identity
from policy import Bucket

class TransportTests(unittest.TestCase):
    def setUp(self):
        app = application({('a','1'): {'tenant':'a','owner':'u','secret':'hidden'}, ('a','2'): {'tenant':'a','owner':'other'}}, Bucket(4,1,lambda:0))
        def middleware(env, start):
            # Fixed synthetic identity selected by the test harness, never headers.
            if self.auth:
                env['lab.identity'] = self.identity
            return app(env,start)
        self.auth = True
        self.identity = Identity('a','u',frozenset({'read'}))
        self.server = make_server('127.0.0.1',0,middleware)
        self.thread = Thread(target=self.server.serve_forever, kwargs={'poll_interval':0.01}, daemon=True)
        self.thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.thread.join, 2)
        self.addCleanup(self.server.shutdown)
    def request(self,path='/records/1',method='GET',headers=None):
        c=HTTPConnection('127.0.0.1',self.server.server_port,timeout=2)
        try:
            c.request(method,path,headers=headers or {})
            r=c.getresponse(); return r.status,dict(r.getheaders()),r.read()
        finally: c.close()
    def test_wire_projection_and_denials(self):
        status,headers,body=self.request()
        self.assertEqual(status,200); self.assertNotIn(b'hidden',body)
        self.assertEqual(headers['Cache-Control'],'no-store')
        self.assertEqual(int(headers['Content-Length']),len(body))
        self.assertEqual(self.request('/records/2')[0],404)
        self.identity=Identity('a','u',frozenset())
        self.assertEqual(self.request()[0],404)
        self.identity=Identity('b','u',frozenset({'read'}))
        self.assertEqual(self.request()[0],404)
        self.assertEqual(self.request()[0],429)
    def test_untrusted_header_and_invalid_route(self):
        self.auth=False
        self.assertEqual(self.request(headers={'X-Tenant':'a','X-Subject':'u'})[0],401)
        self.auth=True
        self.assertEqual(self.request('/records/a%2Fb')[0],400)
        status,headers,_=self.request(method='POST')
        self.assertEqual(status,405); self.assertEqual(headers['Allow'],'GET')
