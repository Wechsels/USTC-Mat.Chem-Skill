from __future__ import annotations

import hashlib
import io
import json
import re
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parent.parent
VALIDATOR = ROOT / "scripts" / "validate_pptx_style.py"
NORMALIZER = ROOT / "scripts" / "normalize_template.py"
TEMPLATE = ROOT / "assets" / "presentations" / "ustc-template.pptx"
EXAMPLE = ROOT / "assets" / "examples" / "mof-on-mof.pptx"
PREVIEWS = ROOT / "references" / "previews"
STANDARD = json.loads((ROOT / "standards" / "presentation.json").read_text(encoding="utf-8"))


def run_script(script: Path, *args: str | Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-X", "utf8", str(script), *map(str, args)],
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=False,
    )


def rewrite_zip_part(source: Path, destination: Path, part: str, transform) -> None:
    with zipfile.ZipFile(source) as original, zipfile.ZipFile(destination, "w") as updated:
        for item in original.infolist():
            data = original.read(item.filename)
            if item.filename == part:
                data = transform(data)
            updated.writestr(item, data)


def text_shape(label: str, pt: int, font: str = "Calibri") -> str:
    return (
        f'<p:sp><p:nvSpPr><p:cNvPr name="{label}"/></p:nvSpPr>'
        f'<p:txBody><a:p><a:r><a:rPr sz="{pt * 100}"><a:latin typeface="{font}"/>'
        '</a:rPr><a:t>Sample</a:t></a:r></a:p></p:txBody></p:sp>'
    )


def geometry(shape: ET.Element) -> list[int]:
    xfrm = shape.find(".//{*}xfrm")
    off, ext = xfrm.find("{*}off"), xfrm.find("{*}ext")
    return [int(n) for n in (off.get("x"), off.get("y"), ext.get("cx"), ext.get("cy"))]


def png_size(file: Path) -> tuple[int, int]:
    with file.open("rb") as f:
        header = f.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Invalid preview: {file}")
    return struct.unpack(">II", header[16:24])


class ValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.deck = Path(temp.name) / "test.pptx"

    def check(self, *args, exit_code=0) -> str:
        result = run_script(VALIDATOR, *args)
        self.assertEqual(result.returncode, exit_code, result.stdout + result.stderr)
        return result.stdout

    def insert(self, extra: str, part: str = "ppt/slides/slide1.xml") -> None:
        end = b"</p:spTree>"
        rewrite_zip_part(TEMPLATE, self.deck, part, lambda d: d.replace(end, extra.encode() + end))

    def test_canonical_template_passes(self) -> None:
        self.assertIn("0 warning(s)", self.check("--verify-template"))

    def test_multiple_related_panels_with_source_are_allowed(self) -> None:
        panels = "<p:pic/><p:pic/>"
        self.insert(panels)
        self.assertIn("[source]", self.check(self.deck))
        self.insert(panels + text_shape("来源_实验批次", 12) + text_shape("Caption_SEM", 14))
        self.assertIn("0 warning(s)", self.check(self.deck))

    def test_role_specific_minimum_sizes(self) -> None:
        self.insert(
            text_shape("Title_claim", 27) + text_shape("Explanation", 17)
            + text_shape("图注_侧视图", 13) + text_shape("Source_paper", 11)
            + text_shape("Page_number", 11)
            + '<p:graphicFrame><a:tbl><a:tr><a:tc><a:txBody><a:p>'
              '<a:pPr><a:defRPr sz="1400"/></a:pPr><a:r><a:t>Data</a:t></a:r>'
              '</a:p></a:txBody></a:tc></a:tr></a:tbl></p:graphicFrame>'
        )
        output = self.check(self.deck, exit_code=1)
        for role in ("title", "body", "auxiliary", "source", "page", "table"):
            self.assertIn(f"({role})", output)
        self.insert(text_shape("Title_claim", 28) + text_shape("Explanation", 18)
                    + text_shape("页码_正文", 12))
        self.assertIn("0 warning(s)", self.check(self.deck))

    def test_font_choices_match_validator(self) -> None:
        fonts = STANDARD["fonts"]
        for face in (fonts["body_latin"], *fonts["latin_alternatives"]):
            self.assertIn(face, STANDARD["validation"]["allowed_explicit_fonts"])
        self.insert(text_shape("Body", 20, "Aptos"))
        self.assertIn("0 warning(s)", self.check(self.deck))
        self.insert(text_shape("Body", 20, "Unlisted Font"))
        self.assertIn("WARNING [font]", self.check(self.deck))

    def test_automatic_page_fields_on_slides_and_unused_layouts(self) -> None:
        for part, obj in (
            ("ppt/slides/slide3.xml", '<p:sp><p:txBody><a:p><a:fld type="slidenum"/>'
                                      '</a:p></p:txBody></p:sp>'),
            ("ppt/slideLayouts/slideLayout12.xml", '<p:sp><p:nvSpPr><p:nvPr>'
                 '<p:ph type="sldNum"/></p:nvPr></p:nvSpPr></p:sp>'),
        ):
            with self.subTest(part=part):
                self.insert(obj, part)
                self.assertIn("[numbering]", self.check(self.deck, exit_code=1))
                clean = self.deck.with_name("clean.pptx")
                result = run_script(NORMALIZER, self.deck, clean)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.check(clean)

    def test_graphic_frame_off_canvas_fails(self) -> None:
        self.insert('<p:graphicFrame><p:xfrm><a:off x="12191000" y="0"/>'
                    '<a:ext cx="100000" cy="100000"/></p:xfrm></p:graphicFrame>')
        self.assertIn("[geometry]", self.check(self.deck, exit_code=1))

    def test_wrong_canvas_fails(self) -> None:
        rewrite_zip_part(TEMPLATE, self.deck, "ppt/presentation.xml",
                         lambda data: data.replace(b'cx="12192000"', b'cx="9144000"'))
        self.assertIn("Slide size must be", self.check(self.deck, exit_code=1))

    def test_forbidden_color_fails(self) -> None:
        rewrite_zip_part(TEMPLATE, self.deck, "ppt/slideLayouts/slideLayout1.xml",
                         lambda data: data.replace(b"004DAA", b"660874", 1))
        self.assertIn("forbidden color", self.check(self.deck, exit_code=1))

    def test_normalizer_preserves_normalized_parts(self) -> None:
        result = run_script(NORMALIZER, TEMPLATE, self.deck)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        with zipfile.ZipFile(TEMPLATE) as original, zipfile.ZipFile(self.deck) as clean:
            self.assertEqual(set(original.namelist()), set(clean.namelist()))
            for name in original.namelist():
                self.assertEqual(original.read(name), clean.read(name), name)

    def test_shared_header_and_layout_family(self) -> None:
        design = STANDARD["body_layout"]
        with zipfile.ZipFile(TEMPLATE) as deck:
            layouts = [
                ET.fromstring(deck.read(n)) for n in deck.namelist()
                if re.fullmatch(r"ppt/slideLayouts/slideLayout\d+\.xml", n)
            ]
            names = [r.find("{*}cSld").get("name") for r in layouts]
            self.assertCountEqual(names, STANDARD["approved_layouts"])
            shared = [n for n, r in zip(names, layouts) if r.get("showMasterSp") != "0"]
            self.assertCountEqual(shared, design["layouts"])
            master = ET.fromstring(deck.read("ppt/slideMasters/slideMaster1.xml"))
            objects = {}
            for obj in master.find(".//{*}spTree"):
                name = obj.find(".//{*}cNvPr")
                if name is None or obj.find(".//{*}xfrm") is None:
                    continue
                x, y, w, h = geometry(obj)
                self.assertFalse(y < 77 * 9525 and w >= 1204 * 9525 and h > 2 * 9525)
                objects[name.get("name")] = (x, y, w, h)
            for name, key in (("USTC title rule", "title_rule"), ("USTC wordmark", "wordmark"),
                              ("Title Placeholder 1", "title"), ("Text Placeholder 2", "content")):
                for actual, expected in zip(objects[name], design[key]):
                    self.assertAlmostEqual(actual / 9525, expected, places=2)

    def test_standard_version_and_template_hash_match(self) -> None:
        self.assertEqual(STANDARD["standard_version"], (ROOT / "VERSION").read_text().strip())
        expected = TEMPLATE.with_suffix(".sha256").read_text().split()[0]
        self.assertEqual(STANDARD["template"]["sha256"], expected)
        self.assertEqual(hashlib.sha256(TEMPLATE.read_bytes()).hexdigest().upper(), expected)

    def test_example_matches_template_and_previews(self) -> None:
        self.assertIn("0 warning(s)", self.check(EXAMPLE))
        self.assertGreater(png_size(PREVIEWS / "overview.png")[0], 0)
        with zipfile.ZipFile(TEMPLATE) as master, zipfile.ZipFile(EXAMPLE) as deck:
            for name in master.namelist():
                if name.startswith(("ppt/slideMasters/", "ppt/slideLayouts/")):
                    self.assertEqual(master.read(name), deck.read(name), name)
            slides = [name for name in deck.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)]
            self.assertEqual(len(slides), 9)
            tables = []
            for i in range(1, 10):
                self.assertEqual(png_size(PREVIEWS / f"{i:02}.png"), (1536, 864))
                root = ET.fromstring(deck.read(f"ppt/slides/slide{i}.xml"))
                numbers = []
                for shape in root.findall(".//{*}sp"):
                    if shape.find(".//{*}cNvPr").get("name") == "Page_number":
                        self.assertIsNone(shape.find(".//{*}ph"))
                        self.assertIsNone(shape.find(".//{*}fld"))
                        numbers.append(shape.findtext(".//{*}t"))
                self.assertEqual(numbers, [] if i == 1 else [str(i - 1)])
                if root.find(".//{*}tbl") is not None:
                    tables.append(i)
                notes = deck.read(f"ppt/notesSlides/notesSlide{i}.xml")
                self.assertIn(b"10.1038/s41467-020-18776-z", notes)
            self.assertEqual(tables, [3, 5, 7, 8, 9])

    def test_chart_and_embedded_data_agree(self) -> None:
        with zipfile.ZipFile(EXAMPLE) as deck:
            chart = next(n for n in deck.namelist() if n.endswith("/chart1.xml"))
            workbook = next(n for n in deck.namelist() if n.endswith(".xlsx"))
            root = ET.fromstring(deck.read(chart))
            cached = [float(v.text) for v in root.findall(".//{*}val//{*}v")]
            self.assertEqual(cached, [0.223, 0.75, 0.845, 0.921, 1.0])
            with zipfile.ZipFile(io.BytesIO(deck.read(workbook))) as xlsx:
                sheet = ET.fromstring(xlsx.read("xl/worksheets/sheet1.xml"))
                data = [float(sheet.findtext(f".//{{*}}c[@r='B{i}']/{{*}}v")) for i in range(2, 7)]
                self.assertEqual(cached, data)


if __name__ == "__main__":
    unittest.main()
