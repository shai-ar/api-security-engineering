"""Regression cases for malformed trusted inputs and redacted transport failures."""
import unittest
from http_adapter import Identity, handle
from policy import Bucket, authorize


class BoundaryContractTests(unittest.TestCase):
    def setUp(self):
        self.identity = Identity("a","u",frozenset({"read"}))
        self.record = {"tenant":"a","owner":"u"}
        self.records = {("a","1"):self.record}
        self.bucket = Bucket(1,1,lambda:0)

    def test_bad_identity_denied_before_budget(self):
        for identity in (Identity("a","u","bread"),Identity("a","u",{"read"}),
                         Identity(" ","u",frozenset({"read"})),
                         Identity("a",True,frozenset({"read"})),
                         Identity("a","u",frozenset({1})),{}):
            with self.subTest(identity=identity):
                self.assertEqual(handle("GET","1",identity,self.records,self.bucket)[0],401)
        self.assertEqual(handle("GET","1",self.identity,self.records,self.bucket)[0],200)

    def test_malformed_policy_scope_and_record(self):
        for scopes in ("bread",None,[1],[""],True):
            self.assertFalse(authorize("a","u",scopes,self.record,"read"))
        for record in (None,[],True,"record"):
            self.assertFalse(authorize("a","u",{"read"},record,"read"))

    def test_malformed_records_are_not_disclosed(self):
        self.records[("a","1")] = []
        self.assertEqual(handle("GET","1",self.identity,self.records,self.bucket)[0],404)

    def test_invalid_direct_route_does_not_consume_quota(self):
        for record in ("a/b","a%2Fb","a b","a"*129,"",True):
            with self.subTest(record=record):
                self.assertEqual(handle("GET",record,self.identity,self.records,self.bucket)[0],400)
        self.assertEqual(handle("GET","1",self.identity,self.records,self.bucket)[0],200)

    def test_unexpected_backend_failure_redacted(self):
        class Broken:
            def get(self, _):
                raise OSError("private internal detail")
        status,headers,body = handle("GET","1",self.identity,Broken(),self.bucket)
        self.assertEqual(status,503)
        self.assertNotIn("private",body)
        self.assertEqual(headers["Cache-Control"],"no-store")

    def test_invalid_bucket_types_and_clock(self):
        for value in (True,False,"1",None,10**1000):
            with self.subTest(value=type(value)):
                with self.assertRaises(ValueError):
                    Bucket(value,1,lambda:0)
                with self.assertRaises(ValueError):
                    Bucket(1,value,lambda:0)
                with self.assertRaises(ValueError):
                    Bucket(1,1,lambda:value)
