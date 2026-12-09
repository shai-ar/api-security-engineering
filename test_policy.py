import unittest
from policy import authorize,Bucket
class Tests(unittest.TestCase):
    def test_auth(self):
        r={"tenant":"a","owner":"u"}
        self.assertTrue(authorize("a","u",{"read"},r,"read"))
        self.assertFalse(authorize("b","u",{"read"},r,"read"))
        self.assertFalse(authorize("a","u",{"read"},r,"write"))
    def test_rate(self):
        t=[0]; b=Bucket(1,1,lambda:t[0])
        self.assertTrue(b.allow()); self.assertFalse(b.allow())
        t[0]=1; self.assertTrue(b.allow())
