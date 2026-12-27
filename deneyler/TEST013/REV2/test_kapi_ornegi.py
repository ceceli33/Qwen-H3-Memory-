"""Küçük örnekte geçici ve kalıcı değişimi ayrı sınar."""
import unittest
from ornek_kapi import ornek


class KapiOrnegi(unittest.TestCase):
    def test_ayni_ag_iki_okuma(self):
        for tohum in (3, 7, 12):
            with self.subTest(tohum=tohum):
                k, a, b = ornek(tohum, 5)
                self.assertEqual(k, 0)
                self.assertEqual(a, b)
                k, a, b = ornek(tohum, 28)
                self.assertGreater(k, 0)
                self.assertGreater(a, b)
