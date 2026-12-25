#!/usr/bin/env python3
"""Validate the single-file site without external dependencies."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"


class SiteParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.anchors = []
        self.scripts = []
        self._script = None

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if values.get("id"):
            self.ids.append(values["id"])
        if tag == "a" and values.get("href", "").startswith("#"):
            self.anchors.append(values["href"][1:])
        if tag == "script" and not values.get("src") and values.get("type") in (None, "text/javascript"):
            self._script = []

    def handle_data(self, data):
        if self._script is not None:
            self._script.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self._script is not None:
            self.scripts.append("".join(self._script))
            self._script = None


def main():
    html = INDEX.read_text(encoding="utf-8")
    parser = SiteParser()
    parser.feed(html)
    errors = []

    duplicates = [item for item, count in Counter(parser.ids).items() if count > 1]
    if duplicates:
        errors.append(f"Duplicate HTML IDs: {', '.join(sorted(duplicates))}")

    missing = sorted({anchor for anchor in parser.anchors if anchor and anchor not in parser.ids})
    if missing:
        errors.append(f"Broken internal anchors: {', '.join('#' + item for item in missing)}")

    referenced_ids = set(re.findall(r"getElementById\(['\"]([^'\"]+)['\"]\)", html))
    missing_refs = sorted(referenced_ids - set(parser.ids))
    if missing_refs:
        errors.append(f"Missing getElementById targets: {', '.join(missing_refs)}")

    for required in ("og:image", "twitter:image", 'id="about"', 'id="projects"'):
        if required not in html:
            errors.append(f"Missing required site feature: {required}")

    for stale in ("Spring AI 2.1.0", "Gemini CLI v0.74.0", "<version>2.1.0</version>"):
        if stale in html:
            errors.append(f"Stale version reference remains: {stale}")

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

    print(f"Site validation passed: {len(parser.ids)} IDs, {len(parser.anchors)} internal anchors, {len(parser.scripts)} inline scripts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
