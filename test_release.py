import asyncio
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch

import install
from net_policy import safe, restrict
import reader


class ReleaseTests(unittest.TestCase):
    def test_service_hosts(self):
        for url in ("https://account.xiaomi.com/", "https://sts.api.io.mi.com/sts",
                    "https://api.io.mi.com/app"):
            handler = AsyncMock(return_value=True)
            self.assertTrue(asyncio.run(restrict(SimpleNamespace(url=url), handler)))
            handler.assert_awaited_once()

    def test_untrusted_urls_never_sent(self):
        for url in ("http://account.xiaomi.com", "https://account.xiaomi.com.example.org",
                    "https://user@account.xiaomi.com", "https://api.io.mi.com:8080",
                    "https://example.org", "https://account.xiaomi.com\\x"):
            handler = AsyncMock()
            with self.assertRaises(ValueError):
                asyncio.run(restrict(SimpleNamespace(url=url), handler))
            handler.assert_not_awaited()

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            existing = Path(d) / "MiClimate"
            existing.mkdir()
            with self.assertRaises(ValueError):
                install.install(Path(d))
            self.assertEqual(list(existing.iterdir()), [])

    def test_no_partial_install(self):
        with tempfile.TemporaryDirectory() as d, patch("install.subprocess.run", side_effect=OSError):
            with self.assertRaises(OSError):
                install.install(Path(d))
            self.assertEqual(list(Path(d).iterdir()), [])

    def test_key_handling(self):
        with tempfile.TemporaryDirectory() as d, patch.object(reader, "DATA", Path(d)):
            value = os.urandom(16)
            reader.store_key(value.hex())
            path = Path(d) / "bind.dpapi"
            self.assertEqual(reader.protect(path.read_bytes(), True), value)
            with self.assertRaises(ValueError):
                reader.store_key("00")
            self.assertEqual(list(Path(d).iterdir()), [path])
            self.assertEqual(reader.protect(path.read_bytes(), True), value)

    def test_no_unauthenticated_binding(self):
        self.assertNotIn(reader.parse(bytes([0, 81, 181, 85, 0]), bytes(6), None)[0],
                         ("ok", "seen"))


if __name__ == "__main__":
    unittest.main()
