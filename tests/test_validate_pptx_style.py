from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
VALIDATOR = ROOT / "scripts" / "validate_pptx_style.py"
TEMPLATE = ROOT / "assets" / "presentations" / "ustc-template.pptx"
STANDARD = ROOT / "standards" / "presentation.json"


def run_validator(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(VALIDATOR), *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def rewrite_zip_part(source: Path, destination: Path, part: str, transform) -> None:
    with zipfile.ZipFile(source, "r") as source_zip, zipfile.ZipFile(
        destination, "w"
    ) as destination_zip:
        for item in source_zip.infolist():
            data = source_zip.read(item.filename)
            if item.filename == part:
                data = transform(data)
            destination_zip.writestr(item, data)


class ValidatorTests(unittest.TestCase):
    def test_canonical_template_passes(self) -> None:
        result = run_validator("--verify-template")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS", result.stdout)

    def test_small_body_and_multiple_pictures(self):
        with tempfile.TemporaryDirectory() as folder:
            deck = Path(folder) / "small.pptx"
            extra = b'<p:sp><p:txBody><a:p><a:r><a:rPr sz="2300"/><a:t>MOF</a:t></a:r></a:p></p:txBody></p:sp><p:pic/><p:pic/>'
            rewrite_zip_part(TEMPLATE, deck, "ppt/slides/slide1.xml",
                             lambda data: data.replace(b"</p:spTree>", extra + b"</p:spTree>"))
            result = run_validator(str(deck))
            self.assertEqual(result.returncode, 1)
            self.assertIn("[size]", result.stdout)
            self.assertIn("[pictures]", result.stdout)

    def test_wrong_canvas_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            deck = Path(temporary) / "wrong-canvas.pptx"
            rewrite_zip_part(
                TEMPLATE,
                deck,
                "ppt/presentation.xml",
                lambda data: data.replace(b'cx="12192000"', b'cx="9144000"'),
            )
            result = run_validator(str(deck))
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("Slide size must be", result.stdout)

    def test_forbidden_color_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            deck = Path(temporary) / "forbidden-color.pptx"
            rewrite_zip_part(
                TEMPLATE,
                deck,
                "ppt/slideLayouts/slideLayout1.xml",
                lambda data: data.replace(b"004DAA", b"660874", 1),
            )
            result = run_validator(str(deck))
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("forbidden color", result.stdout)

    def test_all_layouts_have_no_date_placeholder(self) -> None:
        with zipfile.ZipFile(TEMPLATE, "r") as archive:
            layouts = [
                name
                for name in archive.namelist()
                if name.startswith("ppt/slideLayouts/slideLayout")
                and name.endswith(".xml")
            ]
            self.assertEqual(len(layouts), 12)
            for layout in layouts:
                text = archive.read(layout).decode("utf-8")
                self.assertNotIn('type="dt"', text, layout)
        with zipfile.ZipFile(TEMPLATE, "r") as archive:
            master = archive.read("ppt/slideMasters/slideMaster1.xml").decode("utf-8")
            self.assertNotIn('type="dt"', master)

    def test_standard_and_template_hash_match(self) -> None:
        standard = json.loads(STANDARD.read_text(encoding="utf-8"))
        hash_file = ROOT / "assets" / "presentations" / "ustc-template.sha256"
        expected = hash_file.read_text(encoding="utf-8").split()[0]
        self.assertEqual(standard["template"]["sha256"], expected)
        self.assertTrue(TEMPLATE.is_file())


if __name__ == "__main__":
    unittest.main()
