import json
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path

import intake
import ue_review
import review_project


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
            for name in ("Vael.blend", "Vael.fbx", *(c + ".fbx" for c in ue_review.CLIPS)):
                file = root / "build" / name
                file.write_bytes(name.encode())
                info["files"][file.name] = intake.sha(file)
            (root / "review.json").write_text(json.dumps(info))
            self.assertEqual(ue_review.verify(root), "/Game/Review/vael_test")
            reviewed = Path(tmp) / "record.json"
            reviewed.write_text(json.dumps(record))
            project = Path(tmp) / "test project"
            with self.assertRaises(ValueError):
                review_project.prepare(root, reviewed, project)
            self.assertFalse(project.exists())
            record["rights"] = "internal-review"
            (root / "provenance.json").write_text(json.dumps(record))
            info["provenance"] = intake.sha(root / "provenance.json")
            (root / "review.json").write_text(json.dumps(info))
            with self.assertRaises(ValueError):
                review_project.prepare(root, reviewed, project)
            reviewed.write_text(json.dumps(record))
            (root / "untrusted.py").write_text("raise Exception")
            copied = review_project.prepare(root, reviewed, project)
            self.assertFalse((copied / "untrusted.py").exists())
            self.assertEqual(ue_review.verify(copied), "/Game/Review/vael_test")
            self.assertEqual(list((project / "Content").iterdir()), [])
            plugins = json.loads((project / "Fracture.uproject").read_text())["Plugins"]
            self.assertTrue(any(p["Name"] == "PythonScriptPlugin" and p["TargetAllowList"] == ["Editor"]
                                for p in plugins))
            with self.assertRaises(FileExistsError):
                review_project.prepare(root, reviewed, project)
            with self.assertRaises(FileNotFoundError):
                review_project.run_editor(Path(tmp) / "missing", project, copied)
            (copied / "build/Vael.fbx").write_bytes(b"changed")
            with self.assertRaises(ValueError):
                ue_review.verify(copied)
            self.assertEqual(ue_review.verify(root), "/Game/Review/vael_test")
            for path in (file, root / "candidate.glb", root / "provenance.json"):
                original = path.read_bytes()
                path.write_bytes(original + b" ")
                with self.assertRaises(ValueError):
                    ue_review.verify(root)
                path.write_bytes(original)
            for update in ({"revision": "vael-other"}, {"contract": 0},
                           {"files": {**info["files"], "Other.fbx": "bad"}}):
                (root / "review.json").write_text(json.dumps({**info, **update}))
                with self.assertRaises(ValueError):
                    ue_review.verify(root)
            invalid = dict(record, rights="approved")
            (root / "provenance.json").write_text(json.dumps(invalid))
            info["provenance"] = intake.sha(root / "provenance.json")
            (root / "review.json").write_text(json.dumps(info))
            with self.assertRaises(ValueError):
                ue_review.verify(root)


class Editor(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "vael-test"
        self.root.mkdir()
        (self.root / "review.json").write_text("{}")
        self.saved = Path(tmp.name) / "Saved"
        self.playback = self.saved / "VaelReview.json"
        self.target = "/Game/Review/vael_test"

        class Skeleton:
            def get_path_name(obj):
                return self.target + "/Vael_Skeleton.Vael_Skeleton"

        class Mesh:
            def get_path_name(obj):
                return self.target + "/Vael.Vael"

            def get_editor_property(obj, key):
                return self.skeleton

            def get_bounds(obj):
                return SimpleNamespace(box_extent=SimpleNamespace(z=self.height / 2))

        class Clip:
            def __init__(obj, name):
                obj.name = name

            def get_editor_property(obj, key):
                return self.clip_skeleton

            def get_play_length(obj):
                return self.seconds[obj.name]

            def get_path_name(obj):
                return self.target + "/" + obj.name + "." + obj.name + self.suffix

        self.skeleton = self.clip_skeleton = Skeleton()
        self.height = 192
        self.seconds = dict(ue_review.SECONDS)
        self.suffix = ""
        self.imports = []

        def ingest(tasks):
            task, = tasks
            self.assertEqual(task.destination_path, self.target)
            self.assertFalse(task.replace_existing)
            if task.destination_name != "Vael":
                self.assertIs(task.options.skeleton, self.skeleton)
            self.imports.append(task.destination_name)
            task.imported_object_paths = [task.destination_name]

        ue = SimpleNamespace(
            Skeleton=Skeleton, SkeletalMesh=Mesh, AnimSequence=Clip,
            Paths=SimpleNamespace(project_saved_dir=lambda: str(self.saved),
                                  convert_relative_path_to_full=lambda path: path),
            EditorAssetLibrary=SimpleNamespace(does_directory_exist=lambda path: False),
            AssetToolsHelpers=SimpleNamespace(get_asset_tools=lambda: SimpleNamespace(import_asset_tasks=ingest)),
            AssetImportTask=SimpleNamespace, FbxImportUI=SimpleNamespace,
            FBXImportType=SimpleNamespace(FBXIT_SKELETAL_MESH=0, FBXIT_ANIMATION=1),
            load_asset=lambda name: Mesh() if name == "Vael" else Clip(name))
        for mock in (patch.dict("sys.modules", unreal=ue), patch.object(ue_review, "verify", return_value=self.target)):
            mock.start()
            self.addCleanup(mock.stop)

    def test_playback(self):
        ue_review.run(self.root)
        manifest = json.loads(self.playback.read_text())
        self.assertEqual(manifest["mesh"], self.target + "/Vael.Vael")
        self.assertEqual(manifest["clips"], {c: f"{self.target}/{c}.{c}" for c in ue_review.CLIPS})
        result = json.loads((self.root / "unreal-result.json").read_text())
        self.assertEqual(result["clips"]["Idle"], [manifest["clips"]["Idle"], 4.0])
        with self.assertRaises(FileExistsError):
            ue_review.run(self.root)
        with self.assertRaises(FileExistsError):
            ue_review.publish(self.playback, {})
        self.assertEqual(json.loads(self.playback.read_text()), manifest)
        self.assertEqual(self.imports, ["Vael", *ue_review.CLIPS])

    def rejected(self):
        with self.assertRaises(RuntimeError):
            ue_review.run(self.root)
        self.assertFalse(self.playback.exists())
        self.assertFalse((self.root / "unreal-result.json").exists())

    def test_changed_during_import(self):
        def targets():
            yield self.target
            (self.root / "review.json").write_text("changed")
            yield self.target

        ue_review.verify.side_effect = targets()
        self.rejected()

    def test_existing_report(self):
        report = self.root / "unreal-result.json"
        report.write_text("prior attempt")
        with self.assertRaises(FileExistsError):
            ue_review.run(self.root)
        self.assertFalse(self.imports)
        self.assertEqual(report.read_text(), "prior attempt")
        self.assertFalse(self.playback.exists())

    def test_duration(self):
        for value in (float("nan"), float("inf"), 0, 1.6):
            self.seconds["Sweep"] = value
            self.rejected()

    def test_skeleton(self):
        self.clip_skeleton = object()
        self.rejected()
        self.skeleton = None
        self.rejected()

    def test_scale(self):
        for self.height in (1.92, 19200, float("nan")):
            self.rejected()

    def test_name(self):
        self.suffix = "_001"
        self.rejected()


if __name__ == "__main__":
    unittest.main()
