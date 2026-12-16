import json
import tempfile
import unittest
from pathlib import Path

import intake
import ue_review


class Pipeline(unittest.TestCase):
    def setUp(self):
        self.record = json.loads(Path(__file__).with_name("reference.json").read_text())
        self.source = Path(__file__).resolve().parents[1] / "assets/vael.glb"

    def test_record(self):
        record = dict(self.record, sha256=intake.sha(self.source))
        intake.validate(record, self.source)
        for change in ({"rights": "approved"}, {"revision": "vael-../escape"},
                       {"author": ""}, {"sha256": "0"*64}):
            with self.assertRaises(ValueError):
                intake.validate({**record, **change}, self.source)

    def test_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            # Use current bytes for the generated development fixture only.
            record = dict(self.record, revision="vael-test", sha256=intake.sha(self.source))
            root = intake.prepare(record, self.source, Path(tmp))
            info = json.loads((root / "review.json").read_text())
            self.assertEqual(info["status"], "review-only")
            self.assertEqual(info["files"], {})
            with self.assertRaises(FileExistsError):
                intake.prepare(record, self.source, Path(tmp))
            for name in ("Vael", *ue_review.CLIPS):
                file = root / "build" / (name + ".fbx")
                file.write_bytes(name.encode())
                info["files"][file.name] = intake.sha(file)
            (root / "review.json").write_text(json.dumps(info))
            self.assertEqual(ue_review.verify(root), "/Game/Review/vael_test")
            file.write_bytes(b"replaced")
            with self.assertRaises(ValueError):
                ue_review.verify(root)


if __name__ == "__main__":
    unittest.main()
