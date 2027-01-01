"""SELF-TEST ONLY. Never merge this file. It holds one test that fails on purpose."""

import unittest


class TestSelfTestOfTheLock(unittest.TestCase):
    def test_fails_on_purpose(self) -> None:
        self.assertEqual(1, 2, "This failure is deliberate: it tests the lock on main.")
