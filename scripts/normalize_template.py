#!/usr/bin/env python3
"""Normalize a source PPTX to the approved USTC template settings."""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
}

for prefix, uri in {
    "a": NS["a"],
    "p": NS["p"],
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}.items():
    ET.register_namespace(prefix, uri)


def theme_parts(name: str) -> bool:
    return bool(re.fullmatch(r"ppt/theme/theme\d+\.xml", name))


def shape_parts(name: str) -> bool:
    return bool(
        re.fullmatch(
            r"ppt/(slides/slide|slideLayouts/slideLayout|slideMasters/slideMaster)\d+\.xml",
            name,
        )
    )


def replace_color(parent: ET.Element, name: str, value: str) -> None:
    node = parent.find(f"a:{name}", NS)
    if node is None:
        return
    for child in list(node):
        node.remove(child)
    ET.SubElement(node, f"{{{NS['a']}}}srgbClr", {"val": value})


def normalize_theme(xml_bytes: bytes) -> bytes:
    root = ET.fromstring(xml_bytes)
    color_scheme = root.find(".//a:clrScheme", NS)
    if color_scheme is None:
        raise ValueError("Theme has no color scheme")

    for name in ("accent1", "accent2", "accent3", "accent4", "accent5", "accent6"):
        replace_color(color_scheme, name, "004DAA")
    replace_color(color_scheme, "hlink", "004DAA")
    replace_color(color_scheme, "folHlink", "004DAA")

    for scheme_name in ("majorFont", "minorFont"):
        font_scheme = root.find(f".//a:fontScheme/a:{scheme_name}", NS)
        if font_scheme is None:
            raise ValueError(f"Theme has no {scheme_name}")
        latin = font_scheme.find("a:latin", NS)
        east_asia = font_scheme.find("a:ea", NS)
        complex_script = font_scheme.find("a:cs", NS)
        if latin is None or east_asia is None or complex_script is None:
            raise ValueError(f"Incomplete theme font scheme: {scheme_name}")
        latin.set("typeface", "Times New Roman")
        east_asia.set("typeface", "微软雅黑")
        complex_script.set("typeface", "Times New Roman")

        for font in font_scheme.findall("a:font", NS):
            script = font.get("script", "")
            if script == "Hans":
                font.set("typeface", "微软雅黑")
            elif script == "Latn":
                font.set("typeface", "Times New Roman")

    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def is_date_placeholder(shape: ET.Element) -> bool:
    placeholder = shape.find("p:nvSpPr/p:nvPr/p:ph", NS)
    return placeholder is not None and placeholder.get("type") in {
        "dt",
        "dateTime",
    }


def remove_date_placeholders(root: ET.Element) -> int:
    removed = 0
    for parent in root.iter():
        for child in list(parent):
            if child.tag == f"{{{NS['p']}}}sp" and is_date_placeholder(child):
                parent.remove(child)
                removed += 1
    return removed


def normalize_shapes(xml_bytes: bytes) -> tuple[bytes, int]:
    root = ET.fromstring(xml_bytes)
    removed = remove_date_placeholders(root)
    # Preserve the master's fixed footer and page number.
    for shape in root.findall(".//p:sp", NS):
        ph = shape.find("./p:nvSpPr/p:nvPr/p:ph", NS)
        if ph is None or ph.get("type") in ("sldNum", "ftr", "hdr"):
            continue
        for node in shape.findall(".//a:defRPr", NS):
            if "sz" in node.attrib:
                floor = 3200 if ph.get("type") in ("title", "ctrTitle") else 2400
                node.set("sz", str(max(floor, int(node.get("sz")))))
    for role, size in (("titleStyle", 3200), ("bodyStyle", 2800), ("otherStyle", 2800)):
        for node in root.findall(f".//p:{role}//a:defRPr", NS):
            node.set("sz", str(size))
    for node in root.iter():
        if node.get("typeface") == "Gill Sans MT":
            node.set("typeface", "Times New Roman")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True), removed


def disable_header_footer_date(xml_bytes: bytes) -> bytes:
    root = ET.fromstring(xml_bytes)
    changed = False
    for node in root.findall(".//p:hf", NS):
        if node.get("dt") is not None:
            node.set("dt", "0")
            changed = True
    if not changed:
        return xml_bytes
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def normalize(input_path: Path, output_path: Path) -> dict[str, int]:
    stats = {"themes": 0, "shape_parts": 0, "date_placeholders_removed": 0}
    with zipfile.ZipFile(input_path, "r") as source, zipfile.ZipFile(
        output_path, "w"
    ) as destination:
        for item in source.infolist():
            data = source.read(item.filename)
            if theme_parts(item.filename):
                data = normalize_theme(data)
                stats["themes"] += 1
            elif shape_parts(item.filename):
                data, removed = normalize_shapes(data)
                stats["shape_parts"] += 1
                stats["date_placeholders_removed"] += removed
            elif item.filename == "ppt/presentation.xml":
                data = disable_header_footer_date(data)
            destination.writestr(item, data)
    return stats


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        stats = normalize(args.input.resolve(), args.output.resolve())
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"ERROR: {exc}")
        return 1
    print(
        "Normalized "
        f"{stats['themes']} theme(s), "
        f"{stats['shape_parts']} shape part(s), and removed "
        f"{stats['date_placeholders_removed']} date placeholder(s)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
