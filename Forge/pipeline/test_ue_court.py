"""Offline Basalt audit and simulated Unreal import tests."""
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace as Namespace
import unittest
from unittest.mock import Mock, patch

import ue_court as court


class Properties(Namespace):
    def get_editor_property(self, name):
        return getattr(self, name)

    def set_editor_property(self, name, value):
        setattr(self, name, value)


def asset(name):
    return Namespace(get_path_name=lambda: court.TARGET + "/" + name + "." + name)


class Mesh(Properties):
    def get_path_name(self):
        return court.MESH

    def get_bounds(self):
        return self.bounds


class ReviewSettings(unittest.TestCase):
    def test_guard_and_dawn_materials(self):
        import ue_dawn
        unreal = Mock()
        unreal.EditorAssetLibrary.does_directory_exist.return_value = False
        nodes = []
        def expression(*args):
            nodes.append(Properties())
            return nodes[-1]
        unreal.MaterialEditingLibrary.create_material_expression.side_effect = expression
        with patch.dict("sys.modules",unreal=unreal):
            ue_dawn.run()
            unreal.EditorAssetLibrary.does_directory_exist.return_value = True
            with self.assertRaises(ValueError):
                ue_dawn.veil()
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        self.assertEqual([call.args[:2] for call in tools.create_asset.call_args_list],
                         [("M_Dawn","/Game/Review/Dawn"),("M_Veil","/Game/Review/Veil")])
        self.assertEqual([n.parameter_name for n in nodes if hasattr(n,"parameter_name")],
                         ["DawnTint","Elapsed","VeilTint","Elapsed","Heading"])
        self.assertEqual(unreal.EditorAssetLibrary.save_loaded_asset.call_count,2)

    def test_vael_portrait_landmarks(self):
        from finish_review import atlas
        from ue_livery import has_portrait
        source = Path(__file__).resolve().parents[1] / "assets/vael.glb"
        sheet = atlas(source.read_bytes())
        self.assertTrue(has_portrait(sheet))
        self.assertFalse(has_portrait(sheet[:-1]+bytes([sheet[-1]^1])))

    def test_preserve_network_settings(self):
        from finish_review import add_review_settings
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = root / "Config/DefaultGame.ini"
            config.parent.mkdir()
            original = (Path(__file__).resolve().parents[2] / "Config/DefaultGame.ini").read_text()
            config.write_text(original)
            add_review_settings(root)
            self.assertTrue(config.read_text().startswith(original))
            self.assertIn("bUseZenStore=False", config.read_text().splitlines())
            self.assertIn('Path="/Game/Review"', config.read_text())
            with self.assertRaises(ValueError):
                add_review_settings(root)


class Court(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        dcc = self.root / "DCC"
        dcc.mkdir()
        (self.root / "Basalt.glb").write_bytes(b"glb")
        (dcc / "Basalt.fbx").write_bytes(b"fbx")
        source = court.digest(b"glb")
        common = dict(materials=21, triangles=51458)
        self.manifest = dict(common, status="internal-review", units="metres", sha256=source,
                             bounds=[[-19.58, 0, -14.58], [19.58, 9.028, 14.58]])
        entry = dict(common, minimum=[-19.58, -14.58, 0], maximum=[19.58, 14.58, 9.028],
                     textures=4, assignments={str(i): court.digest(bytes([i])) for i in range(4)})
        self.audit = dict(source=source, files={"Basalt.fbx": court.digest(b"fbx")}, glb=entry, fbx=entry.copy())
        self.records()
        self.receipt = self.root / "Saved" / "CourtReview.json"

        self.slots = [Properties(material_interface=asset(f"M{i}")) for i in range(21)]
        self.textures = [asset(f"T{i}") for i in range(4)]
        self.mesh = Mesh(static_materials=self.slots, bounds=Namespace(
            box_extent=Namespace(x=1958, y=1458, z=451.4), origin=Namespace(x=0, y=0, z=451.4)))
        self.ue = ue = Mock()
        ue.Paths.convert_relative_path_to_full.return_value = str(self.receipt.parent)
        ue.EditorAssetLibrary.does_directory_exist.return_value = False
        ue.EditorAssetLibrary.does_asset_exist.return_value = False
        ue.FbxImportUI.side_effect = lambda: Properties(static_mesh_import_data=Properties())
        ue.AssetImportTask.side_effect = lambda: Namespace(imported_object_paths=[court.MESH])
        ue.StaticMesh = Mesh
        ue.MaterialInstanceConstant = type("Instance", (Properties,), {})
        ue.load_asset.return_value = self.mesh
        ue.get_editor_subsystem.return_value.get_simple_collision_count.return_value = 0
        ue.MaterialEditingLibrary.get_used_textures.return_value = self.textures
        self.ingest = ue.AssetToolsHelpers.get_asset_tools.return_value.import_asset_tasks
        mock = patch.dict("sys.modules", unreal=ue)
        mock.start()
        self.addCleanup(mock.stop)

    def records(self):
        (self.root / "Basalt.json").write_text(json.dumps(self.manifest))
        (self.root / "DCC/audit.json").write_text(json.dumps(self.audit))

    def reject(self):
        with self.assertRaises((ValueError, RuntimeError)):
            court.run(self.root)
        self.assertFalse(self.receipt.exists())

    def test_import(self):
        court.run(self.root)
        task, = self.ingest.call_args.args[0]
        self.assertEqual(task.destination_path, "/Game/Review/Basalt")
        self.assertEqual(task.destination_name, "BasaltCourt")
        self.assertFalse(task.replace_existing)
        self.assertTrue(task.options.import_materials and task.options.import_textures)
        self.assertTrue(task.options.static_mesh_import_data.combine_meshes)
        self.assertFalse(task.options.static_mesh_import_data.auto_generate_collision)
        receipt = json.loads(self.receipt.read_text())
        self.assertEqual(receipt["mesh"], "/Game/Review/Basalt/BasaltCourt.BasaltCourt")
        self.assertEqual(receipt["dimensionsCm"], [3916, 2916, 902.8])
        self.assertEqual(receipt["originCm"], [0, 0, 451.4])
        self.assertEqual(receipt["materials"], 21)
        self.assertEqual(receipt["textures"], 4)
        for key, value in court.verify(self.root).items():
            self.assertEqual(receipt[key], value)
        with self.assertRaises(FileExistsError):
            court.run(self.root)
        with self.assertRaises(FileExistsError):
            court.publish(self.receipt, {})
        self.assertEqual(json.loads(self.receipt.read_text()), receipt)
        self.ingest.assert_called_once()

    def test_existing_assets(self):
        self.ue.EditorAssetLibrary.does_directory_exist.return_value = True
        self.reject()
        self.ingest.assert_not_called()

    def test_tampering(self):
        for name in ("Basalt.glb", "DCC/Basalt.fbx"):
            file = self.root / name
            content = file.read_bytes()
            file.write_bytes(b"changed")
            self.reject()
            file.write_bytes(content)
        self.audit["source"] = "0"*64
        self.records()
        self.reject()
        self.ingest.assert_not_called()

    def test_invalid_audit(self):
        for key, value in (("materials", 20), ("triangles", 1), ("maximum", [1, 2, 3]),
                           ("textures", 3), ("assignments", {})):
            with patch.dict(self.audit["fbx"], {key: value}):
                self.records()
                self.reject()
        self.ingest.assert_not_called()

    def test_change_during_import(self):
        def change(tasks):
            self.manifest["revision"] = "other"
            self.records()
        self.ingest.side_effect = change
        self.reject()

    def test_dimensions_and_origin(self):
        for vector, axis, wrong in ((self.mesh.bounds.origin, "z", 0), (self.mesh.bounds.origin, "y", 2),
                                     (self.mesh.bounds.box_extent, "x", 19.58),
                                     (self.mesh.bounds.box_extent, "y", float("nan"))):
            with patch.object(vector, axis, wrong):
                self.reject()

    def test_commandlet_instances(self):
        ue = self.ue
        ue.get_editor_subsystem.return_value = None
        default = ue.get_default_object.return_value
        default.get_simple_collision_count.return_value = 0
        for i, slot in enumerate(self.slots):
            slot.material_interface = ue.MaterialInstanceConstant(
                get_path_name=asset(f"M{i}").get_path_name,
                texture_parameter_values=[Properties(parameter_value=self.textures[i % 4])])
        self.assertEqual(court.inspect_mesh(ue, self.mesh)["textures"], 4)
        ue.MaterialEditingLibrary.get_used_textures.assert_not_called()
        default.get_simple_collision_count.return_value = 1
        self.reject()
        default.get_simple_collision_count.return_value = 0
        self.slots[0].material_interface.texture_parameter_values[0].parameter_value = None
        self.reject()

    def test_collision(self):
        self.ue.get_editor_subsystem.return_value.get_simple_collision_count.return_value = 1
        self.reject()

    def test_materials_and_textures(self):
        self.textures.pop()
        self.reject()
        self.textures.append(asset("T3"))
        self.slots.pop()
        self.reject()

    def test_mesh_count_and_path(self):
        self.ue.AssetImportTask.side_effect = lambda: Namespace(imported_object_paths=[court.MESH]*2)
        self.reject()
        self.ue.AssetImportTask.side_effect = lambda: Namespace(imported_object_paths=[court.MESH])
        self.mesh.get_path_name = lambda: court.MESH + "_001"
        self.reject()


if __name__ == "__main__":
    unittest.main()
