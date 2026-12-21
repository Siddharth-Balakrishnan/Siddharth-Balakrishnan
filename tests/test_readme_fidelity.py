"""Contract checks for the static, GitHub-compatible README panels."""
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


class ReadmeFidelityTests(unittest.TestCase):
    def test_readme_images_exist_and_have_alternatives(self):
        source = (ROOT / "README.md").read_text()
        images = re.findall(r'<img src="([^"]+)"(?: width="\d+")? alt="([^"]+)">|!\[([^\]]+)\]\(([^)]+)\)', source)
        self.assertEqual(len(images), 19)
        for src, alt, markdown_alt, markdown_src in images:
            path = src or markdown_src
            self.assertTrue(alt or markdown_alt, path)
            self.assertTrue((ROOT / path).is_file(), path)
        mobile = re.findall(r'<source media="\(max-width: 600px\)" srcset="([^"]+)">', source)
        self.assertEqual(len(mobile), 10)
        for path in mobile:
            self.assertTrue((ROOT / path).is_file(), path)
        self.assertIn('<p align="center">', source)
        for name in ("linkedin", "email", "github"):
            self.assertIn(f'<a href=', source)
            self.assertIn(f'assets/readme/contact-{name}.svg', source)

    def test_svg_panels_are_self_contained_xml(self):
        for path in (ROOT / "assets/readme").rglob("*.svg"):
            raw = path.read_text()
            root = ET.fromstring(raw)
            self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
            self.assertIn("viewBox", root.attrib)
            for forbidden in ("<script", "foreignObject", "https://", "http://www.w3.org/1999/xhtml"):
                self.assertNotIn(forbidden, raw, str(path))

    def test_content_links_and_workflow_scope(self):
        source = (ROOT / "README.md").read_text()
        for link in ("https://deshran.tech", "https://github.com/Siddharth-Balakrishnan/sign_learn_prototype",
                     "https://linkedin.com/in/siddharthb-dev", "mailto:siddharthbalad@gmail.com",
                     "https://github.com/Siddharth-Balakrishnan"):
            self.assertIn(link, source)
        self.assertNotIn("siddharthb.dev", source)
        self.assertIn("<details>", source)
        workflow = (ROOT / ".github/workflows/refresh-profile.yml").read_text()
        self.assertIn("17 */6 * * *", workflow)
        self.assertIn("git add -- assets/generated/stats.svg assets/generated/contribution-rack.svg", workflow)


if __name__ == "__main__":
    unittest.main()
