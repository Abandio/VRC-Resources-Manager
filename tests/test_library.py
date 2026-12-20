"""Offline tests. Use disposable directories and never open Explorer."""

import io
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / ".agents/skills/vrc-resource-import/scripts"))
import intake
from intake import lib
import transfer
import preview


def package(path, member):
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr(member, "fixture")
    return path


@unittest.skipUnless(os.name == "nt", "Windows file handling")
class TestCatalog(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = base = Path(tmp.name).resolve()
        app = base / "app"
        override = patch.multiple(
            lib, APP=app, ROOT=app / "Library", DATA=app / "data", CACHE=app / "cache"
        )
        override.start()
        self.addCleanup(override.stop)
        lib.initialize()
        self.inbox = intake.inbox()

    def test_empty_add_edit_and_open(self):
        catalog = lib.Catalog()
        self.assertEqual(catalog.rows, {})
        form = dict(
            zone=lib.SELF_ZONE,
            name="별빛・星光",
            cat="Blender 工程",
            models="",
            notes="v1",
        )
        with self.assertRaises(ValueError):
            catalog.change("add", {**form, "name": "../outside"})
        catalog.change("add", form)
        folder = lib.ROOT / lib.SELF_ZONE / "1 별빛・星光"
        (folder / "project.blend").write_bytes(b"example")
        catalog.refresh()
        catalog.change("favorite", dict(id=1, value=True))
        catalog.change("edit", dict(**form, id=1))
        with patch.object(os, "startfile") as open_folder:
            catalog.change("open", dict(id=1))
            open_folder.assert_called_once_with(str(folder))
        with self.assertRaises(ValueError):
            catalog.change("open", dict(id=1, file="../unknown"))
        self.assertTrue(lib.Catalog().item(1)["fav"])
        self.assertEqual(lib.Catalog().item(1)["notes"], "v1")

    def test_group_supplement_preview_and_undo(self):
        source = self.base / "downloads"
        a = package(source / "KT909.zip", "Spring_Dress_시폰.unitypackage")
        b = package(source / "Spring_Dress_Lime_v2.zip", "ライム/Dress.prefab")
        plan = intake.scan([source])
        self.assertEqual(len(plan["items"]), 1)
        g = plan["items"][0]
        self.assertEqual(set(g["models"]), {"Chiffon", "Lime"})
        stream = io.BytesIO()
        Image.new("RGB", (16, 16), "white").save(stream, "PNG")
        g["cover"] = preview.save(
            stream.getvalue(), dict(source="fixture", ref="sample")
        )
        self.assertFalse(transfer.apply(plan, True)[0])
        self.assertFalse(lib.Catalog().rows)
        first, record = transfer.apply(plan)
        c = transfer.verify(record)
        self.assertTrue(c.thumb(1))
        self.assertEqual(c.item(1)["count"], 3)
        self.assertTrue(a.is_file() and b.is_file())
        self.assertIsNone(transfer.apply(intake.scan([source]))[0])
        update = package(self.inbox / "Spring_Dress_v3.zip", "마누카/Dress.prefab")
        second, record = transfer.apply(intake.scan())
        self.assertFalse(update.exists())
        self.assertIn("Manuka", lib.Catalog().item(1)["models"])
        with self.assertRaises(ValueError):
            transfer.undo(first)
        transfer.undo(second)
        self.assertTrue(update.exists())
        transfer.undo(first)
        self.assertFalse(lib.Catalog().rows)

    def test_stale_plan_and_rollback(self):
        top = self.inbox / "Harbor World"
        src = package(top / "v1/world.zip", "Assets/Harbor.unity")
        plan = intake.scan()
        self.assertEqual(plan["items"][0]["zone"], "World")
        package(top / "v2/world.zip", "Assets/Harbor2.unity")
        with self.assertRaises(ValueError):
            transfer.apply(plan)
        with patch.object(transfer, "verify", side_effect=ValueError("simulated")):
            with self.assertRaises(ValueError):
                transfer.apply(intake.scan())
        self.assertTrue(src.exists())
        self.assertFalse(lib.Catalog().rows)
        batch, run = transfer.apply(intake.scan())
        self.assertTrue(
            all(
                Path(op["dst"]).parent == lib.ROOT / "World" / "1 Harbor World"
                for op in run["ops"]
            )
        )
        transfer.undo(batch)

    def test_project_keeps_relative_paths(self):
        project = self.inbox / "Moonlight"
        (project / "Textures").mkdir(parents=True)
        (project / "moon.blend").write_bytes(b"sample")
        texture = project / "Textures" / "test.png"
        texture.write_bytes(b"texture")
        batch, record = transfer.apply(intake.scan())
        item = lib.Catalog().item(1)
        self.assertEqual(item["zone"], lib.SELF_ZONE)
        self.assertFalse(item["cover"])
        self.assertEqual(
            (lib.ROOT / item["folder"] / "Textures/test.png").read_bytes(),
            texture.read_bytes(),
        )
        self.assertFalse(transfer.apply(intake.scan())[0])
        transfer.undo(batch)


if __name__ == "__main__":
    unittest.main()
