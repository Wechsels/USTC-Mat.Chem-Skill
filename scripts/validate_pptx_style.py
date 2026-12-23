#!/usr/bin/env python3
"""Validate a PPTX against the USTC Materials Chemistry presentation standard."""

from __future__ import annotations

import argparse
import hashlib
import json
import posixpath
import re
import sys
import zipfile
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET


REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_STANDARD = REPO_ROOT / "standards" / "presentation.json"

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}


@dataclass(frozen=True)
class Issue:
    level: str
    area: str
    message: str

    def render(self) -> str:
        return f"{self.level.upper():5} [{self.area}] {self.message}"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def xml_from_zip(archive: zipfile.ZipFile, name: str) -> ET.Element:
    try:
        return ET.fromstring(archive.read(name))
    except KeyError as exc:
        raise ValueError(f"Missing required PPTX part: {name}") from exc
    except ET.ParseError as exc:
        raise ValueError(f"Invalid XML in {name}: {exc}") from exc


def part_rels_name(part_name: str) -> str:
    directory, filename = posixpath.split(part_name)
    return posixpath.join(directory, "_rels", f"{filename}.rels")


def resolve_target(source_part: str, target: str) -> str:
    source_dir = posixpath.dirname(source_part)
    # OPC relationships can be package-absolute or relative to the owning part.
    return posixpath.normpath(posixpath.join(source_dir, target)).lstrip("/")


def check_canvas(
    archive: zipfile.ZipFile, standard: dict, issues: list[Issue]
) -> None:
    root = xml_from_zip(archive, "ppt/presentation.xml")
    size = root.find("p:sldSz", NS)
    if size is None:
        issues.append(Issue("error", "canvas", "Missing p:sldSz in presentation.xml"))
        return

    expected_width = int(standard["canvas"]["width_emu"])
    expected_height = int(standard["canvas"]["height_emu"])
    actual_width = int(size.get("cx", "0"))
    actual_height = int(size.get("cy", "0"))
    if (actual_width, actual_height) != (expected_width, expected_height):
        issues.append(
            Issue(
                "error",
                "canvas",
                "Slide size must be "
                f"{expected_width}x{expected_height} EMU; found "
                f"{actual_width}x{actual_height} EMU",
            )
        )


def slide_parts(archive: zipfile.ZipFile) -> list[str]:
    return sorted(
        (
            name
            for name in archive.namelist()
            if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)
        ),
        key=lambda name: int(re.search(r"(\d+)", posixpath.basename(name)).group(1)),
    )


def all_layout_parts(archive: zipfile.ZipFile) -> set[str]:
    return {
        name
        for name in archive.namelist()
        if re.fullmatch(r"ppt/slideLayouts/slideLayout\d+\.xml", name)
    }


def all_master_parts(archive: zipfile.ZipFile) -> set[str]:
    return {
        name
        for name in archive.namelist()
        if re.fullmatch(r"ppt/slideMasters/slideMaster\d+\.xml", name)
    }


def theme_parts(archive: zipfile.ZipFile) -> set[str]:
    return {
        name
        for name in archive.namelist()
        if re.fullmatch(r"ppt/theme/theme\d+\.xml", name)
    }


def used_layouts(
    archive: zipfile.ZipFile, slides: list[str], issues: list[Issue]
) -> tuple[dict[str, str], set[str], set[str]]:
    layout_names: dict[str, str] = {}
    used_layout_parts: set[str] = set()
    used_master_parts: set[str] = set()

    for slide_part in slides:
        rels_name = part_rels_name(slide_part)
        if rels_name not in archive.namelist():
            issues.append(Issue("error", "layout", f"{slide_part} has no relationships part"))
            continue

        rels = xml_from_zip(archive, rels_name)
        layout_target = None
        for rel in rels.findall("rel:Relationship", NS):
            if rel.get("Type", "").endswith("/slideLayout"):
                layout_target = rel.get("Target")
                break
        if not layout_target:
            issues.append(Issue("error", "layout", f"{slide_part} has no slideLayout relationship"))
            continue

        layout_part = resolve_target(slide_part, layout_target)
        used_layout_parts.add(layout_part)
        try:
            layout_root = xml_from_zip(archive, layout_part)
        except ValueError as exc:
            issues.append(Issue("error", "layout", str(exc)))
            continue

        common_slide_data = layout_root.find("p:cSld", NS)
        layout_name = (
            common_slide_data.get("name", "") if common_slide_data is not None else ""
        )
        layout_names[slide_part] = layout_name

        layout_rels_name = part_rels_name(layout_part)
        if layout_rels_name in archive.namelist():
            layout_rels = xml_from_zip(archive, layout_rels_name)
            for rel in layout_rels.findall("rel:Relationship", NS):
                if rel.get("Type", "").endswith("/slideMaster"):
                    target = rel.get("Target")
                    if target:
                        used_master_parts.add(resolve_target(layout_part, target))

    return layout_names, used_layout_parts, used_master_parts


def check_layouts(
    layout_names: dict[str, str], approved_layouts: list[str], issues: list[Issue]
) -> None:
    approved = set(approved_layouts)
    for slide_part, layout_name in layout_names.items():
        if layout_name not in approved:
            issues.append(
                Issue(
                    "error",
                    "layout",
                    f"{slide_part} uses unapproved layout '{layout_name}'",
                )
            )


def check_parts_for_colors_and_fonts(
    archive: zipfile.ZipFile,
    parts: set[str],
    standard: dict,
    issues: list[Issue],
) -> None:
    forbidden_colors = {
        value.lstrip("#").upper()
        for value in standard["colors"].get("forbidden_element_colors", [])
    }
    allowed_fonts = {
        value.casefold()
        for value in standard["validation"].get("allowed_explicit_fonts", [])
    }

    for part in sorted(parts):
        if part not in archive.namelist():
            continue
        root = xml_from_zip(archive, part)

        for node in root.findall(".//a:srgbClr", NS):
            value = node.get("val", "").upper()
            if value in forbidden_colors:
                issues.append(
                    Issue(
                        "error",
                        "color",
                        f"{part} uses forbidden color #{value}",
                    )
                )

        typefaces = {n.get("typeface", "") for n in root.findall(".//*[@typeface]")}
        for typeface in sorted(typefaces):
            if typeface and typeface.casefold() not in allowed_fonts:
                issues.append(
                    Issue(
                        "warning" if part.startswith("ppt/slides/") else "error",
                        "font",
                        f"{part} uses '{typeface}' outside the configured fonts. "
                        "Check availability, glyphs and consistency.",
                    )
                )


def solid_color_value(parent: ET.Element) -> str:
    node = parent.find("a:srgbClr", NS)
    if node is not None:
        return node.get("val", "").upper()
    node = parent.find("a:sysClr", NS)
    if node is not None:
        return node.get("lastClr", "").upper()
    return ""


def check_theme(
    archive: zipfile.ZipFile, standard: dict, issues: list[Issue]
) -> None:
    themes = theme_parts(archive)
    if not themes:
        issues.append(Issue("error", "theme", "PPTX contains no theme part"))
        return

    primary = standard["colors"]["primary"].lstrip("#").upper()
    latin = standard["fonts"]["latin"]
    east_asia = standard["fonts"]["east_asia"]

    for part in sorted(themes):
        root = xml_from_zip(archive, part)
        scheme = root.find(".//a:clrScheme", NS)
        if scheme is None:
            issues.append(Issue("error", "theme", f"{part} has no color scheme"))
            continue
        for name in (
            "accent1",
            "accent2",
            "accent3",
            "accent4",
            "accent5",
            "accent6",
            "hlink",
            "folHlink",
        ):
            color = scheme.find(f"a:{name}", NS)
            actual = solid_color_value(color) if color is not None else ""
            if actual != primary:
                issues.append(
                    Issue(
                        "error",
                        "theme",
                        f"{part} {name} must be #{primary}; found "
                        f"{'#' + actual if actual else 'none'}",
                    )
                )

        for scheme_name in ("majorFont", "minorFont"):
            font_scheme = root.find(f".//a:fontScheme/a:{scheme_name}", NS)
            if font_scheme is None:
                issues.append(
                    Issue("error", "theme", f"{part} has no {scheme_name}")
                )
                continue
            latin_node = font_scheme.find("a:latin", NS)
            east_asia_node = font_scheme.find("a:ea", NS)
            if latin_node is None or latin_node.get("typeface") != latin:
                issues.append(
                    Issue(
                        "error",
                        "theme",
                        f"{part} {scheme_name} Latin font must be '{latin}'",
                    )
                )
            if east_asia_node is None or east_asia_node.get("typeface") != east_asia:
                issues.append(
                    Issue(
                        "error",
                        "theme",
                        f"{part} {scheme_name} East Asian font must be '{east_asia}'",
                    )
                )


def check_automatic_fields(
    archive: zipfile.ZipFile, parts: set[str], issues: list[Issue]
) -> None:
    for part in sorted(parts):
        if part not in archive.namelist():
            continue
        root = xml_from_zip(archive, part)
        if root.find(".//p:ph[@type='sldNum']", NS) is not None or any(
            node.get("type", "").lower() == "slidenum" for node in root.findall(".//a:fld", NS)
        ):
            issues.append(Issue("error", "numbering", f"{part} contains automatic slide numbering"))
        for placeholder in root.findall(".//p:ph", NS):
            if placeholder.get("type") in {"dt", "dateTime"}:
                issues.append(
                    Issue(
                        "error",
                        "date",
                        f"{part} contains a native date placeholder",
                    )
                )


def check_brand_color(
    archive: zipfile.ZipFile, parts: set[str], standard: dict, issues: list[Issue]
) -> None:
    expected = standard["colors"]["primary"].lstrip("#").upper()
    found = False
    for part in parts:
        if part not in archive.namelist():
            continue
        root = xml_from_zip(archive, part)
        for node in root.findall(".//a:srgbClr", NS):
            if node.get("val", "").upper() == expected:
                found = True
                break
        if found:
            break
    if not found:
        issues.append(
            Issue(
                "error",
                "color",
                f"Primary blue #{expected} was not found in slides, layouts, or masters",
            )
        )


def check_off_canvas_geometry(
    archive: zipfile.ZipFile,
    parts: set[str],
    standard: dict,
    issues: list[Issue],
) -> None:
    width = int(standard["canvas"]["width_emu"])
    height = int(standard["canvas"]["height_emu"])
    tolerance = int(standard["validation"]["geometry_tolerance_emu"])

    for part in sorted(parts):
        if part not in archive.namelist():
            continue
        root = xml_from_zip(archive, part)
        for transform in root.findall(".//a:xfrm", NS) + root.findall(".//p:xfrm", NS):
            offset = transform.find("a:off", NS)
            extent = transform.find("a:ext", NS)
            if offset is None or extent is None:
                continue
            x = int(offset.get("x", "0"))
            y = int(offset.get("y", "0"))
            cx = int(extent.get("cx", "0"))
            cy = int(extent.get("cy", "0"))
            if cx <= 0 or cy <= 0:
                continue
            if (
                x < -tolerance
                or y < -tolerance
                or x + cx > width + tolerance
                or y + cy > height + tolerance
            ):
                issues.append(
                    Issue(
                        "error",
                        "geometry",
                        f"{part} contains an object outside the slide canvas "
                        f"({x},{y},{cx},{cy})",
                    )
                )


def check_static_dates(
    archive: zipfile.ZipFile, parts: set[str], issues: list[Issue]
) -> None:
    pattern = re.compile(r"^\d{4}/\d{1,2}/\d{1,2}$")
    today = date.today()
    for part in sorted(parts):
        if part not in archive.namelist():
            continue
        root = xml_from_zip(archive, part)
        for text_node in root.findall(".//a:t", NS):
            value = (text_node.text or "").strip()
            if pattern.fullmatch(value) and value != f"{today.year}/{today.month}/{today.day}":
                issues.append(
                    Issue(
                        "warning",
                        "date",
                        f"{part} contains static date '{value}'; confirm or update it",
                    )
                )


def text_role(shape: ET.Element, placeholder: str, label: str) -> str:
    name = label.strip().casefold()
    if placeholder in ("title", "ctrTitle") or name == "title" or name.startswith(("标题_", "title_")):
        return "title"
    if shape.find(".//a:tbl", NS) is not None:
        return "table"
    if name.startswith(("来源_", "source_", "reference_")):
        return "source"
    if name.startswith(("页码_", "page_")):
        return "page"
    if name.startswith(("图注_", "图例_", "坐标_", "caption_", "legend_", "axis_")):
        return "auxiliary"
    return "body"


def check_classroom(root: ET.Element, part: str, rules: dict, issues: list[Issue]) -> None:
    has_source = False
    for shape in root.findall(".//p:sp", NS) + root.findall(".//p:graphicFrame", NS):
        ph = shape.find(".//p:ph", NS)
        role = ph.get("type", "") if ph is not None else ""
        if role in ("sldNum", "hdr"):
            continue
        name = shape.find(".//p:cNvPr", NS)
        label = name.get("name", "") if name is not None else ""
        kind = text_role(shape, role, label)
        content = " ".join(t.text or "" for t in shape.findall(".//a:t", NS)).strip()
        if not content:
            continue
        if kind == "source" or re.search(
            r"\bet al\.|\bdoi\b|10\.\d{4,9}/|^source\b|来源|改绘|等[，,]", content, re.I
        ):
            has_source = True
        if role == "ftr" and kind != "source":
            continue
        minimum = rules.get(f"minimum_{kind}_font_pt", rules["minimum_auxiliary_font_pt"])
        for fit in shape.findall(".//a:bodyPr/a:normAutofit", NS):
            if int(fit.get("fontScale", "100000")) < 100000:
                issues.append(Issue("warning", "autofit", f"{part} {label}: text has been shrunk"))
                break
        for paragraph in shape.findall(".//a:p", NS):
            default = paragraph.find("a:pPr/a:defRPr", NS)
            for run in paragraph.findall("a:r", NS):
                if not (run.findtext("a:t", "", NS) or "").strip():
                    continue
                props = run.find("a:rPr", NS)
                size = props.get("sz") if props is not None else None
                if size is None and default is not None:
                    size = default.get("sz")
                if size and int(size) < minimum * 100:
                    issues.append(Issue("error", "size", f"{part} {label} ({kind}): {int(size)/100:g} pt < {minimum} pt"))
                    break
    # Several panels can establish one claim. Their relationship is a visual check.
    exhibits = root.find(".//p:pic", NS) is not None or root.find(".//p:graphicFrame", NS) is not None
    if rules.get("require_visible_source_for_external_data") and exhibits and not has_source:
        issues.append(Issue("warning", "source", f"{part}: check the source for external exhibits"))


def validate_deck(
    deck_path: Path, standard: dict, verify_template: bool = False
) -> list[Issue]:
    issues: list[Issue] = []
    if not deck_path.is_file():
        return [Issue("error", "file", f"Deck not found: {deck_path}")]

    template = standard["template"]
    if verify_template:
        expected_hash = template["sha256"].upper()
        actual_hash = sha256(deck_path)
        if actual_hash != expected_hash:
            issues.append(
                Issue(
                    "error",
                    "template",
                    f"Template SHA256 mismatch: expected {expected_hash}, found {actual_hash}",
                )
            )

    try:
        with zipfile.ZipFile(deck_path) as archive:
            if "ppt/presentation.xml" not in archive.namelist():
                return issues + [
                    Issue("error", "file", "File is not a valid PPTX package")
                ]

            check_canvas(archive, standard, issues)
            slides = slide_parts(archive)
            if not slides:
                issues.append(Issue("error", "slides", "Deck contains no slides"))
                return issues

            if verify_template:
                expected_count = int(template["slide_count"])
                if len(slides) != expected_count:
                    issues.append(
                        Issue(
                            "error",
                            "template",
                            f"Template must contain {expected_count} slides; found {len(slides)}",
                        )
                    )

            layout_names, layout_parts, master_parts = used_layouts(
                archive, slides, issues
            )
            check_layouts(
                layout_names, standard["approved_layouts"], issues
            )

            if verify_template:
                layout_parts = all_layout_parts(archive)
                master_parts = all_master_parts(archive)

            used_parts = set(slides) | layout_parts | master_parts
            check_parts_for_colors_and_fonts(
                archive, used_parts, standard, issues
            )
            check_theme(archive, standard, issues)
            # An unused layout can reintroduce a second page number when inserting slides.
            check_automatic_fields(
                archive, set(slides) | all_master_parts(archive) | all_layout_parts(archive), issues
            )
            check_brand_color(archive, layout_parts | master_parts, standard, issues)
            check_off_canvas_geometry(archive, set(slides), standard, issues)
            check_static_dates(archive, used_parts, issues)
            for slide in slides:
                check_classroom(xml_from_zip(archive, slide), slide, standard["content_rules"], issues)
    except zipfile.BadZipFile:
        issues.append(Issue("error", "file", "File is not a valid ZIP-based PPTX"))
    except ValueError as exc:
        issues.append(Issue("error", "file", str(exc)))

    return issues


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate a PPTX against the USTC materials chemistry style."
    )
    parser.add_argument("deck", nargs="?", help="PPTX file to validate")
    parser.add_argument(
        "--verify-template",
        action="store_true",
        help="Validate the bundled canonical template and its SHA256",
    )
    parser.add_argument(
        "--standard",
        type=Path,
        default=DEFAULT_STANDARD,
        help="Path to presentation.json",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        standard = json.loads(args.standard.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR [standard] {exc}")
        return 1

    if args.verify_template:
        deck_path = REPO_ROOT / standard["template"]["path"]
    elif args.deck:
        deck_path = Path(args.deck).expanduser().resolve()
    else:
        print("ERROR [arguments] Provide a deck path or use --verify-template")
        return 1

    issues = validate_deck(deck_path, standard, verify_template=args.verify_template)
    for issue in issues:
        print(issue.render())

    errors = sum(issue.level == "error" for issue in issues)
    warnings = sum(issue.level == "warning" for issue in issues)
    if errors:
        print(f"FAIL: {errors} error(s), {warnings} warning(s)")
        return 1
    print(f"PASS: 0 errors, {warnings} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
