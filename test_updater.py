import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import updater


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.data = b"test installer"
        self.asset = {
            "name": updater.NAME, "state": "uploaded", "size": len(self.data),
            "browser_download_url": f"https://github.com/{updater.REPO}/releases/download/v1.10.0/{updater.NAME}",
            "digest": "sha256:" + hashlib.sha256(self.data).hexdigest(),
        }
        self.release = {"tag_name": "v1.10.0", "prerelease": False,
                        "draft": False, "assets": [self.asset]}

    def test_newer_stable_only(self):
        self.assertEqual(updater.latest_asset(self.release, "1.9.0"), self.asset)
        for version in ("1.10.0", "2.0.0"):
            self.assertIsNone(updater.latest_asset(self.release, version))
        for key in ("draft", "prerelease"):
            self.assertIsNone(updater.latest_asset(dict(self.release, **{key: True}), "1.0.0"))

    def test_reject_untrusted_asset(self):
        for key, value in (("browser_download_url", "https://example.org/file"),
                           ("digest", None), ("size", 0)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                updater.latest_asset(dict(self.release, assets=[dict(self.asset, **{key: value})]), "1.0.0")

    def test_download_and_verify(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for data in (self.data[:-1], self.data + b"x", b"x" * len(self.data)):
                with patch("updater.fetch", side_effect=lambda url, limit, file: file.write(data)), self.assertRaises(ValueError):
                    updater.download(self.asset, root)
                self.assertEqual(list(root.iterdir()), [])
            with patch("updater.fetch", side_effect=lambda url, limit, file: file.write(self.data)):
                path = updater.download(self.asset, root)
            with patch("updater.fetch") as fetch:
                self.assertEqual(updater.download(self.asset, root), path)
                fetch.assert_not_called()
            path.write_bytes(b"x" * len(self.data))
            with patch("subprocess.Popen") as launch, self.assertRaises(ValueError):
                updater.install_on_exit((path, self.asset))
            launch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
