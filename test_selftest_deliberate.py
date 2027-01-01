"""SELF-TEST ONLY. Never merge this file. It holds one deliberately skipped test."""

import unittest


class SelfTest(unittest.TestCase):
    @unittest.skip("deliberate, for the self-test")
    def test_deliberately_skipped(self) -> None:
        pass
