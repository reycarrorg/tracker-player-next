"""Exercise exact parsed identities using synthetic manifests only."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from artwork import ArtworkCatalog


class ArtworkIdentityTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.pair = ("Café", 'Set "A"')
        self.data = {"schema": 2, "assets": {}, "groups": {}}

    def add(self, group):
        content = str(len(self.data["assets"])).encode()
        digest = hashlib.sha256(content).hexdigest()
        filename = digest + ".png"
        asset_id = "bundle-" + digest[:24]
        (self.root / filename).write_bytes(content)
        self.data["assets"][asset_id] = {
            "file": filename, "sha256": digest, "bytes": len(content)
        }
        self.data["groups"][group] = {
            "assetId": asset_id, "sourceUrl": "https://example.org/fixture",
            "caption": "Test", "exportEligible": False
        }

    def load(self):
        (self.root / "manifest.json").write_text(json.dumps(self.data), encoding="utf-8")
        return ArtworkCatalog(self.root, {self.pair})

    def test_escaped_unicode_and_whitespace(self):
        self.add(json.dumps(self.pair))
        result = self.load().for_group(*self.pair)
        self.assertIsNotNone(result)
        self.assertFalse(result["exportEligible"])
        self.assertEqual(result["caption"], "Test")

    def test_whitespace_only(self):
        self.add(json.dumps(self.pair, ensure_ascii=False, indent=2))
        self.assertIsNotNone(self.load().for_group(*self.pair))

    def test_escaping_only(self):
        self.add(json.dumps(self.pair, separators=(",", ":")))
        self.assertIsNotNone(self.load().for_group(*self.pair))

    def test_equivalent_duplicate_without_coverage_constraint(self):
        self.add(json.dumps(self.pair))
        self.add(ArtworkCatalog.key(*self.pair))
        (self.root / "manifest.json").write_text(json.dumps(self.data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            ArtworkCatalog(self.root)

    def test_equivalent_duplicate_with_coverage_constraint(self):
        self.add(ArtworkCatalog.key(*self.pair))
        self.add(json.dumps(self.pair))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.load()

    def test_identical_json_members_are_not_overwritten_during_parsing(self):
        self.add(ArtworkCatalog.key(*self.pair))
        raw = json.dumps(self.data)
        groups = json.dumps(self.data["groups"])
        encoded = raw.replace(groups, "{" + groups[1:-1] + "," + groups[1:-1] + "}")
        (self.root / "manifest.json").write_text(encoded, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            ArtworkCatalog(self.root)

    def test_exact_unmodified_strings_only(self):
        self.add(ArtworkCatalog.key(*self.pair))
        art = self.load()
        for name in ("CAFÉ", "Cafe\u0301", "Café ", "Cafe"):
            with self.subTest(name=name):
                self.assertIsNone(art.for_group(name, self.pair[1]))
