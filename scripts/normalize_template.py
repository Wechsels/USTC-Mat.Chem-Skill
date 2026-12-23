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


def remove_automatic_fields(root: ET.Element) -> tuple[int, int]:
    dates = numbers = 0
    for parent in root.iter():
        for child in list(parent):
            kind = child.get("type", "")
            if child.tag == f"{{{NS['p']}}}sp":
                ph = child.find("p:nvSpPr/p:nvPr/p:ph", NS)
                if ph is None:
                    continue
                kind = ph.get("type", "")
                if kind in ("dt", "dateTime"):
                    parent.remove(child)
                    dates += 1
                elif kind == "sldNum":
                    parent.remove(child)
                    numbers += 1
            elif child.tag == f"{{{NS['a']}}}fld" and kind.lower() == "slidenum":
                parent.remove(child)
                numbers += 1
    for hf in root.findall(".//p:hf", NS):
        hf.attrib.update(dt="0", sldNum="0")
    return dates, numbers


def normalize_shapes(xml_bytes: bytes) -> tuple[bytes, int, int]:
    root = ET.fromstring(xml_bytes)
    dates, numbers = remove_automatic_fields(root)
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
    return ET.tostring(root, encoding="utf-8", xml_declaration=True), dates, numbers


def disable_header_footer_fields(xml_bytes: bytes) -> bytes:
    root = ET.fromstring(xml_bytes)
    changed = False
    for node in root.findall(".//p:hf", NS):
        node.attrib.update(dt="0", sldNum="0")
        changed = True
    if not changed:
        return xml_bytes
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def position(shape: ET.Element, x: float, y: float, w: float, h: float) -> None:
    """Position an existing USTC master object in 1280 x 720 coordinates."""
    transform = shape.find("p:spPr/a:xfrm", NS)
    if transform is None:
        raise ValueError("Missing USTC placeholder geometry")
    for child, keys, values in (("off", ("x", "y"), (x, y)), ("ext", ("cx", "cy"), (w, h))):
        node = transform.find(f"a:{child}", NS)
        for key, value in zip(keys, values):
            node.set(key, str(round(value * 9525)))


# These are the five layouts that display the body master. The other seven
# have independent branding and title colors, including white on blue.
BODY_LAYOUTS = {"标题和内容", "两栏内容", "比较", "仅标题", "标题和竖排文字"}


def body_placeholder_style(shape: ET.Element, title: bool, heading: bool) -> None:
    body = shape.find("p:txBody/a:bodyPr", NS)
    for fit in ("normAutofit", "spAutoFit"):
        for child in body.findall(f"a:{fit}", NS):
            body.remove(child)
    if body.find("a:noAutofit", NS) is None:
        ET.SubElement(body, f"{{{NS['a']}}}noAutofit")
    body.attrib.update(lIns="0", rIns="0", tIns="0", bIns="0")
    if title:
        body.set("anchor", "ctr")
    styles = shape.find("p:txBody/a:lstStyle", NS)
    level = styles.find("a:lvl1pPr", NS)
    if level is None:
        level = ET.SubElement(styles, f"{{{NS['a']}}}lvl1pPr")
    props = level.find("a:defRPr", NS)
    if props is None:
        props = ET.SubElement(level, f"{{{NS['a']}}}defRPr")
    props.set("sz", "3200" if title else "2200")
    props.set("b", "1" if title or heading else "0")
    for child in list(props):
        if child.tag in (f"{{{NS['a']}}}solidFill", f"{{{NS['a']}}}latin"):
            props.remove(child)
    fill = ET.Element(f"{{{NS['a']}}}solidFill")
    ET.SubElement(fill, f"{{{NS['a']}}}srgbClr", val="004DAA" if title or heading else "202C3A")
    props.insert(0, fill)
    props.insert(1, ET.Element(f"{{{NS['a']}}}latin", typeface="Calibri"))


def compact_body(xml_bytes: bytes) -> bytes:
    """Adapt the bundled master without changing the title style on separate layouts."""
    root = ET.fromstring(xml_bytes)
    common = root.find("p:cSld", NS)
    master = root.tag == f"{{{NS['p']}}}sldMaster"
    name = common.get("name", "")
    if not master and name not in BODY_LAYOUTS:
        return xml_bytes
    tree = common.find("p:spTree", NS)
    if master:
        # Identify the top band, not the bottom one with the same original name.
        band = next((s for s in tree.findall("p:sp", NS)
                     if s.find("p:nvSpPr/p:cNvPr", NS).get("id") == "16"), None)
        mark = tree.find("p:pic", NS)
        if band is None or mark is None:
            raise ValueError("Expected the bundled USTC body master")
        position(band, 38, 77, 1204, 2)
        band.find("p:nvSpPr/p:cNvPr", NS).set("name", "USTC title rule")
        style = band.find("p:style", NS)
        if style is not None:
            band.remove(style)
        # The blue bilingual lockup already exists on the cover.
        position(mark, 1000, 18, 242, 242 * 1604 / 9564)
        mark.find("p:nvPicPr/p:cNvPr", NS).set("name", "USTC wordmark")

    for shape in tree.findall("p:sp", NS):
        ph = shape.find("p:nvSpPr/p:nvPr/p:ph", NS)
        if ph is None or ph.get("type") in ("sldNum", "ftr", "hdr"):
            continue
        title = ph.get("type") == "title"
        index = int(ph.get("idx", "0"))
        heading = name == "比较" and index in (1, 3)
        body_placeholder_style(shape, title, heading)
        if title:
            if master:
                position(shape, 38, 3, 938, 72)
        elif name in ("两栏内容", "比较"):
            left = index <= (2 if name == "比较" else 1)
            top = 145 if name == "比较" and not heading else 96
            position(shape, 38 if left else 654, top, 588, 42 if heading else 624 - top)
        elif master or name == "标题和内容":
            position(shape, 38, 96, 1204, 528)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def normalize(input_path: Path, output_path: Path) -> dict[str, int]:
    if input_path.resolve() == output_path.resolve():
        raise ValueError("Write the normalized template to a separate file")
    stats = {"themes": 0, "shape_parts": 0, "date_placeholders_removed": 0, "numbers_removed": 0}
    with zipfile.ZipFile(input_path, "r") as source:
        if "ppt/media/image2.png" not in source.namelist():
            raise ValueError("Missing the bundled USTC cover wordmark")
        parts = []
        for item in source.infolist():
            data = source.read(item.filename)
            if theme_parts(item.filename):
                data = normalize_theme(data)
                stats["themes"] += 1
            elif shape_parts(item.filename):
                data, removed, numbers = normalize_shapes(data)
                if not item.filename.startswith("ppt/slides/"):
                    data = compact_body(data)
                stats["shape_parts"] += 1
                stats["date_placeholders_removed"] += removed
                stats["numbers_removed"] += numbers
            elif item.filename == "ppt/slideMasters/_rels/slideMaster1.xml.rels":
                # Do not replace the white seal on the agenda and section pages.
                data = data.replace(b'Target="../media/image1.png"', b'Target="../media/image2.png"')
            elif item.filename == "ppt/presentation.xml":
                data = disable_header_footer_fields(data)
            parts.append((item, data))
    with zipfile.ZipFile(output_path, "w") as destination:
        for item, data in parts:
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
        f"{stats['shape_parts']} shape part(s). Removed "
        f"{stats['date_placeholders_removed']} date placeholder(s) and "
        f"{stats['numbers_removed']} automatic slide number(s)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
