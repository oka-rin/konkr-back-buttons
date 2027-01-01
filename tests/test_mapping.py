import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main


class Mappings(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        model = root / "model"
        model.write_bytes(b"KONKR Pocket FIT Elite\0")
        self.enterContext(patch.object(main, "MODEL", model))
        self.enterContext(patch.object(main, "DRIVER", root))
        self.dev = root / "serial1-0"
        self.dev.mkdir()
        self.left = self.dev / "key_lc_back"
        self.right = self.dev / "key_rc_back"
        self.left.write_bytes(b"1 13\n")
        self.right.write_bytes(b"255 255\n")
        self.plugin = main.Plugin()

    async def test_detect(self):
        result = await self.plugin.get_mappings()
        self.assertEqual(result["buttons"], {"left": "L3", "right": "factory"})
        self.assertEqual(set(result["options"]), set(main.TARGETS))

    async def test_set_and_restore(self):
        reply = await self.plugin.set_mapping("right", "R3", "factory")
        self.assertEqual(reply["buttons"]["right"], "R3")
        self.assertEqual(self.right.read_text().strip(), "1 14")
        self.assertTrue((await self.plugin.set_mapping("right", "factory", "R3"))["ok"])
        self.assertEqual(self.right.read_text().strip(), "255 255")
        self.assertEqual(self.left.read_bytes(), b"1 13\n")

    async def test_existing_and_invalid_never_write(self):
        with patch.object(Path, "write_text", side_effect=AssertionError):
            self.assertTrue((await self.plugin.set_mapping("left", "L3", "L3"))["ok"])
            for args in (("left", "A", "B"), ("left", "bogus", "L3"),
                         ("../key_rc_shoulder", "A", "L3"), ([], "B", "L3")):
                self.assertFalse((await self.plugin.set_mapping(*args))["ok"])

    async def test_rejected_write(self):
        with patch.object(Path, "write_text", side_effect=PermissionError):
            self.assertFalse((await self.plugin.set_mapping("left", "A", "L3"))["ok"])

    async def test_unknown_mapping(self):
        self.right.write_bytes(b"2 48\n")
        self.assertFalse((await self.plugin.set_mapping("right", "A", "unknown:2,48"))["ok"])
        self.assertEqual(self.right.read_bytes(), b"2 48\n")

    async def test_wrong_device(self):
        main.MODEL.write_bytes(b"Other\0")
        self.assertFalse((await self.plugin.get_mappings())["ok"])
        self.assertFalse((await self.plugin.set_mapping("left", "B", "L3"))["ok"])
