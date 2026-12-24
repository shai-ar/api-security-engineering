import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from policy import authorize, Bucket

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
    def test_concurrent_capacity(self):
        b = Bucket(7, 1, lambda: 0)
        barrier = Barrier(16, timeout=5)
        def request(_):
            barrier.wait()
            return b.allow()
        with ThreadPoolExecutor(max_workers=16) as pool:
            self.assertEqual(sum(pool.map(request, range(16))), 7)
        self.assertFalse(b.allow())
    def test_nonfinite_configuration(self):
        for value in (float('nan'), float('inf'), -float('inf')):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    Bucket(value, 1, lambda: 0)
                with self.assertRaises(ValueError):
                    Bucket(1, value, lambda: 0)
    def test_clock_regression(self):
        t = [10]
        b = Bucket(1, 1, lambda: t[0])
        self.assertTrue(b.allow())
        t[0] = 9
        self.assertFalse(b.allow())
        t[0] = 11
        self.assertTrue(b.allow())
    def test_nonfinite_clock(self):
        t = [0]
        b = Bucket(1, 1, lambda: t[0])
        t[0] = float('nan')
        with self.assertRaises(ValueError):
            b.allow()
        t[0] = 0
        self.assertTrue(b.allow())
