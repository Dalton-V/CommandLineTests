import json
import unittest
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory

from fixture_versions import LABELS, TRANSFORMS, git, next_tag


class FixtureVersions(unittest.TestCase):
    def setUp(self):
        repo = self.enterContext(TemporaryDirectory())
        self.enterContext(chdir(repo))
        git("init", "-q")
        git("config", "user.name", "Fixture Tests")
        git("config", "user.email", "tests@example.com")
        git("config", "commit.gpgSign", "false")
        Path(TRANSFORMS).parent.mkdir()
        Path(TRANSFORMS).write_text('{"Card": []}')
        Path(LABELS).write_text('{"a.png": "Card"}')
        Path("a.png").write_bytes(b"image")
        Path("b.png").write_bytes(b"unlabeled")
        self.commit()

    def commit(self):
        git("add", "-A")
        git("commit", "-qm", "Update fixtures")

    def test_first_release_and_retry(self):
        # All changes before the first release belong to v1, including relabeling.
        Path(LABELS).write_text('{"a.png": "Card", "b.png": "Card"}')
        self.commit()
        self.assertEqual(next_tag(), "v1.0.0")
        git("tag", "v1.0.0")
        self.assertIsNone(next_tag())

    def test_labeled_addition(self):
        git("tag", "v1.9.0")
        git("tag", "v1.10.3")
        git("tag", "v2.0.0-rc.1")
        Path("new image.png").write_bytes(b"new")
        Path(LABELS).write_text('{"new image.png": "Card", "a.png": "Card"}')
        self.commit()
        self.assertEqual(next_tag(), "v1.11.0")

    def test_rename_before_another_push(self):
        git("tag", "v1.2.3")
        Path("b.png").rename("renamed.png")
        self.commit()
        Path("c.png").write_bytes(b"new")
        self.commit()
        self.assertEqual(next_tag(), "v2.0.0")

    def test_replacement_and_removal(self):
        git("tag", "v1.2.3")
        Path("b.png").write_bytes(b"replacement")
        self.commit()
        self.assertEqual(next_tag(), "v2.0.0")
        Path("b.png").unlink()
        self.commit()
        self.assertEqual(next_tag(), "v2.0.0")

    def test_distortion_changes(self):
        git("tag", "v1.2.3")
        for labels in [{}, {"a.png": "Unknown"}, {"a.png": "Card", "b.png": "Card"}]:
            with self.subTest(labels=labels):
                Path(LABELS).write_text(json.dumps(labels))
                self.commit()
                self.assertEqual(next_tag(), "v2.0.0")
        Path(LABELS).write_text('{"a.png": "Card"}')
        Path(TRANSFORMS).write_text('{"Card": [[1]]}')
        self.commit()
        self.assertEqual(next_tag(), "v2.0.0")

    def test_unknown_transform_blocks_release(self):
        git("tag", "v1.2.3")
        Path("c.png").write_bytes(b"new")
        Path(LABELS).write_text('{"a.png": "Card", "c.png": "Missing"}')
        self.commit()
        with self.assertRaisesRegex(ValueError, "Missing"):
            next_tag()

    def test_documentation(self):
        git("tag", "v1.2.3")
        Path("README.md").write_text("Updated")
        self.commit()
        self.assertEqual(next_tag(), "v1.2.4")
