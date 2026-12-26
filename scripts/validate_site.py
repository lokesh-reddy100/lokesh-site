#!/usr/bin/env python3
"""Validate the single-file site and companion metadata without external dependencies."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"


class SiteParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.anchors = []
        self.aria_refs = []
        self.external_blank_links = []
        self.malformed_attrs = []
        self.h1_count = 0
        self.styles = []
        self.scripts = []
        self._style = None
        self._script = None

    def handle_starttag(self, tag, attrs):
        values = {}
        for name, val in attrs:
            if not name or not re.fullmatch(r"[a-zA-Z_:][-a-zA-Z0-9_:.]*", name) or name.startswith(("http:", "https:")):
                self.malformed_attrs.append((tag, name, val))
            else:
                values[name] = val

        if values.get("id"):
            self.ids.append(values["id"])

        for attr_name in ("aria-controls", "aria-labelledby"):
            if values.get(attr_name):
                for target in values[attr_name].split():
                    self.aria_refs.append((attr_name, target))

        if tag == "a":
            href = values.get("href", "")
            if href.startswith("#"):
                self.anchors.append(href[1:])
            if values.get("target") == "_blank":
                rel_tokens = set((values.get("rel") or "").split())
                self.external_blank_links.append((href, rel_tokens))

        if tag == "h1":
            self.h1_count += 1

        if tag == "style":
            self._style = []

        if tag == "script" and not values.get("src") and values.get("type") in (None, "text/javascript"):
            self._script = []

    def handle_data(self, data):
        if self._style is not None:
            self._style.append(data)
        if self._script is not None:
            self._script.append(data)

    def handle_endtag(self, tag):
        if tag == "style" and self._style is not None:
            self.styles.append("".join(self._style))
            self._style = None
        if tag == "script" and self._script is not None:
            self.scripts.append("".join(self._script))
            self._script = None


def check_css_braces(css):
    cleaned = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    cleaned = re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', "", cleaned)
    depth = 0
    for ch in cleaned:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def main():
    html = INDEX.read_text(encoding="utf-8")
    parser = SiteParser()
    parser.feed(html)
    errors = []

    if parser.malformed_attrs:
        sample = "; ".join(f"<{t}> attr={n!r}" for t, n, _ in parser.malformed_attrs[:5])
        errors.append(f"Malformed HTML attributes detected: {sample}")

    id_set = set(parser.ids)
    duplicates = [item for item, count in Counter(parser.ids).items() if count > 1]
    if duplicates:
        errors.append(f"Duplicate HTML IDs: {', '.join(sorted(duplicates))}")

    missing = sorted({anchor for anchor in parser.anchors if anchor and anchor not in id_set})
    if missing:
        errors.append(f"Broken internal anchors: {', '.join('#' + item for item in missing)}")

    missing_aria = sorted({f"{attr}={target}" for attr, target in parser.aria_refs if target not in id_set})
    if missing_aria:
        errors.append(f"Broken ARIA ID references: {', '.join(missing_aria)}")

    unsafe_links = [href for href, rel in parser.external_blank_links if not {"noopener", "noreferrer"}.issubset(rel)]
    if unsafe_links:
        errors.append(f"target='_blank' links missing rel='noopener noreferrer': {', '.join(unsafe_links)}")

    if parser.h1_count != 1:
        errors.append(f"Expected exactly 1 <h1> heading, found {parser.h1_count}")

    referenced_ids = set(re.findall(r"getElementById\(['\"]([^'\"]+)['\"]\)", html))
    missing_refs = sorted(referenced_ids - id_set)
    if missing_refs:
        errors.append(f"Missing getElementById targets: {', '.join(missing_refs)}")

    for required in (
        "og:image",
        "twitter:image",
        "social-preview.png",
        'id="about"',
        'id="projects"',
        'html[data-theme="light"]',
        'html[data-theme="dark"]',
        "@media (prefers-reduced-motion: reduce)",
    ):
        if required not in html:
            errors.append(f"Missing required site feature: {required}")

    for idx, css in enumerate(parser.styles, start=1):
        if not check_css_braces(css):
            errors.append(f"Unbalanced CSS braces in <style> block {idx}")

    for stale in (
        "Spring AI 2.1.0",
        "Gemini CLI v0.74.0",
        "<version>2.1.0</version>",
        "Google ADK for Java 2.0.0",
        "<version>2.0.0</version>",
        "spring-ai-starter-model-vertex-ai-gemini",
        "<spring-boot.version>4.2.0</spring-boot.version>",
        "GA · Nov 20, 2026",
    ):
        if stale in html:
            errors.append(f"Stale version or artifact reference remains: {stale}")

    for asset in ("robots.txt", "sitemap.xml", "social-preview.svg", "social-preview.png"):
        if not (ROOT / asset).is_file():
            errors.append(f"Missing companion file: {asset}")

    sitemap = ROOT / "sitemap.xml"
    if sitemap.is_file():
        try:
            ET.fromstring(sitemap.read_text(encoding="utf-8"))
        except ET.ParseError as exc:
            errors.append(f"Invalid sitemap.xml: {exc}")

    for index, script in enumerate(parser.scripts, start=1):
        if not script.strip():
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as handle:
            handle.write(script)
            path = handle.name
        result = subprocess.run(["node", "--check", path], text=True, capture_output=True)
        Path(path).unlink(missing_ok=True)
        if result.returncode:
            errors.append(f"JavaScript syntax error in inline script {index}:\n{result.stderr.strip()}")

    if errors:
        print("Site validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(
        f"Site validation passed: {len(parser.ids)} IDs, {len(parser.anchors)} internal anchors, "
        f"{len(parser.aria_refs)} ARIA refs, {len(parser.scripts)} inline scripts."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
