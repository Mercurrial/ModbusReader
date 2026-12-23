"""Validate the bilingual MkDocs output after a strict build (stdlib only)."""
import gzip
import json
from pathlib import Path
import re
import sys
from urllib.parse import urljoin
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://modbusreader.ru/"
PRIVATE = {"engineering-notes.md", "site-plan.md"}
HEADING_IDS = re.compile(r"^#+ .+?\{ #([^ ]+) \}", re.M)


def check_examples(docs):
    """Standalone RTU frames in the reference and the lab's FLOAT example."""
    import struct

    for page in (docs / "modbus").rglob("*.md"):
        for line in page.read_text("utf-8").splitlines():
            if not re.fullmatch(r"(?:[A-F0-9]{2} ){4,}[A-F0-9]{2}", line):
                continue
            crc = 0xFFFF
            for byte in bytes.fromhex(line):
                crc ^= byte
                for _ in range(8):
                    crc = (crc >> 1) ^ (0xA001 if crc & 1 else 0)
            if crc:
                raise ValueError(f"{page}: invalid RTU CRC in {line}")
    project = json.loads((docs / "examples/lab.mbproj").read_text("utf-8"))
    value = project["profile"]["registers"][0]["default"]
    words = struct.pack(">f", float(value)).hex().upper()
    if project["connection"]["order_float"] != "ABCD" or words != "41C4CCCD":
        raise ValueError("Lab temperature must encode to 41C4 CCCD in ABCD order")


def check_downloads(site, docs):
    """Both languages link to the same project and macro files."""
    pages = {
        "examples/lab/": ["examples/lab.mbproj"],
        "examples/automation/": ["examples/automation/bench.mbproj"],
        "examples/automation/macros/": [
            "examples/automation/macros/check.py", "examples/automation/macros/watch.py",
        ],
    }
    for route, downloads in pages.items():
        for path in downloads:
            if (site / path).read_bytes() != (docs / path).read_bytes():
                raise ValueError(f"{path}: published download differs from source")
        for prefix in ("", "en/"):
            page = site / prefix / route / "index.html"
            html = page.read_text("utf-8")
            links = {urljoin(ORIGIN + prefix + route, href)
                     for href in re.findall(r'<a [^>]*href="([^"]+)"', html)}
            for path in downloads:
                if ORIGIN + path not in links:
                    raise ValueError(f"{page}: missing download link to {path}")


def check_site(site):
    sitemap = (site / "sitemap.xml").read_bytes()
    if gzip.decompress((site / "sitemap.xml.gz").read_bytes()) != sitemap:
        raise ValueError("Compressed sitemap differs from sitemap.xml")
    urls = {loc.text for loc in ET.fromstring(sitemap).findall("{*}url/{*}loc")}
    expected = set()
    docs = ROOT / "docs"
    check_examples(docs)
    check_downloads(site, docs)
    for src in docs.rglob("*.md"):
        if src.name in PRIVATE:
            continue
        if src.name.endswith(".en.md"):
            if not src.with_suffix("").with_suffix(".md").exists():
                raise ValueError(f"{src}: missing Russian version")
            continue
        twin = src.with_suffix(".en.md")
        if not twin.exists():
            raise ValueError(f"{src}: missing English version")
        if HEADING_IDS.findall(src.read_text("utf-8")) != HEADING_IDS.findall(twin.read_text("utf-8")):
            raise ValueError(f"{src}: translated heading IDs differ")
        path = src.relative_to(docs).with_suffix("")
        if path.name == "index":
            path = path.parent
        route = path.as_posix() + "/" if path.parts else ""
        languages = {"ru": ORIGIN + route, "en": ORIGIN + "en/" + route,
                     "x-default": ORIGIN + route}
        for lang, prefix in (("ru", ""), ("en", "en")):
            file = site / prefix / path / "index.html"
            html = file.read_text("utf-8")
            canonical = languages[lang]
            expected.add(canonical)
            if f'<link rel="canonical" href="{canonical}">' not in html:
                raise ValueError(f"{file}: expected canonical {canonical}")
            for locale, url in languages.items():
                if f'<link rel="alternate" href="{url}" hreflang="{locale}">' not in html:
                    raise ValueError(f"{file}: missing alternate for {locale}")
            if len(re.findall(r"<h1\b", html)) != 1 or not re.search(r"<title>[^<]+</title>", html):
                raise ValueError(f"{file}: expected a title and one h1")
            schemas = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
            if not any("@graph" in json.loads(schema) for schema in schemas):
                raise ValueError(f"{file}: missing schema.org graph")
    if urls != expected:
        raise ValueError(f"Sitemap and page URLs differ: {sorted(urls ^ expected)}")
    print(f"Checked {len(expected)} pages in two languages.")


if __name__ == "__main__":
    check_site(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "site")
