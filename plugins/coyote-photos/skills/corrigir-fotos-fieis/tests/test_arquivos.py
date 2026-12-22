"""Regressão de limites em arquivos locais, com imagens sintéticas."""
from suporte import Case, S, Image
from arquivos import open_image, regular, report, check_path, FORMATS
from comparacao import blind
from unittest.mock import patch
import ast


class Files(Case):
    def test_formats(self):
        self.assertEqual(FORMATS, ("JPEG", "PNG", "WEBP"))
        for fmt in FORMATS:
            sample = self.root / (fmt + ".bin")
            self.im.save(sample, fmt)
            with open_image(sample) as im:
                self.assertEqual(im.format, fmt)

    def test_reject_other_formats(self):
        other = self.root / "other.png"
        self.im.save(other, "TIFF")
        with self.assertRaises(OSError):
            open_image(other)
        with self.assertRaises(OSError):
            blind([self.src, other], self.root / "panel")
        self.assertFalse((self.root / "panel").exists())

    def test_limits_before_processing(self):
        with self.assertRaises(ValueError):
            open_image(self.src, pixels=64)
        with self.assertRaises(ValueError):
            regular(self.src, 10)
        with self.assertRaises(ValueError):
            regular(self.root, 10000)
        sample = self.root / "mask.png"
        self.im.convert("L").convert("I;16").save(sample)
        with self.assertRaises(ValueError):
            open_image(sample)

    def test_links(self):
        with patch.object(type(self.src), "is_symlink", return_value=True):
            with self.assertRaises(ValueError):
                check_path(self.src)
        if hasattr(self.src, "is_junction"):
            with patch.object(type(self.src), "is_junction", return_value=True):
                with self.assertRaises(ValueError):
                    check_path(self.src)

    def test_report(self):
        doc = self.root / "sample.report.json"
        doc.write_text("[]", encoding="utf8")
        with self.assertRaises(ValueError):
            report(doc)
        with doc.open("wb") as stream:
            stream.truncate(4*1024*1024+1)
        with self.assertRaises(ValueError):
            report(doc)

    def test_pillow_policy(self):
        for script in S.glob("*.py"):
            if script.name.startswith("test_"):
                continue
            tree = ast.parse(script.read_text("utf8"))
            for node in ast.walk(tree):
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    names = [alias.name for alias in node.names]
                    names.append(getattr(node, "module", "") or "")
                    for name in names:
                        self.assertNotIn("ImageMath", name.split("."), script.name)
                if isinstance(node, ast.Call) and ast.unparse(node.func) == "Image.open":
                    self.assertIn("formats", {k.arg for k in node.keywords}, script.name)
