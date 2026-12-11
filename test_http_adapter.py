import unittest
from http_adapter import Identity, handle
from policy import Bucket

class BoundaryTests(unittest.TestCase):
    def setUp(self):
        self.identity = Identity('a', 'u', frozenset({'read'}))
        self.private_fixture = 'synthetic-only-private-field'
        self.records = {('a','1'): {'tenant':'a','owner':'u','secret':self.private_fixture}, ('b','2'): {'tenant':'b','owner':'u'}, ('a','3'): {'tenant':'a','owner':'other'}}
        self.bucket = Bucket(10,1,lambda:0)
    def call(self, key='1', method='GET', identity=True):
        return handle(method,key,self.identity if identity else None,self.records,self.bucket)
    def test_allowed_projection(self):
        status, headers, body = self.call()
        self.assertEqual(status,200)
        self.assertEqual(headers['Cache-Control'],'no-store')
        self.assertNotIn(self.private_fixture,body)
        self.assertNotIn('secret',body)
    def test_non_disclosure(self):
        self.assertEqual(self.call('2'),self.call('3'))
        self.assertEqual(self.call('2'),self.call('missing'))
        self.assertEqual(self.call('2')[0],404)
    def test_boundary(self):
        self.assertEqual(self.call(identity=False)[0],401)
        self.assertEqual(self.call(method='POST')[0],405)
        self.assertEqual(self.call('')[0],400)
    def test_rate(self):
        self.bucket = Bucket(1,1,lambda:0)
        self.assertEqual(self.call()[0],200)
        self.assertEqual(self.call()[0],429)
    def test_redaction(self):
        class Broken:
            def allow(self): raise RuntimeError('secret internal detail')
        self.bucket = Broken()
        result = self.call()
        self.assertEqual(result[0],503)
        self.assertNotIn('secret',result[2])
