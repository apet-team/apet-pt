import tempfile
import unittest
from pathlib import Path

from scripts.build_site import build_site, discover_sponsors


class DiscoverSponsorsTests(unittest.TestCase):
    def test_discovers_uploaded_logo_and_website_from_filename(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            tier_dir = root / "sponsors" / "Gold"
            tier_dir.mkdir(parents=True)
            (tier_dir / "Acme Labs--www.acme.example.png").write_bytes(b"logo")

            sponsors = discover_sponsors(root / "sponsors")

        acme = next(sponsor for sponsor in sponsors if sponsor["name"] == "Acme Labs")
        self.assertEqual(acme["tier"], "Gold")
        self.assertEqual(
            acme["logo"],
            "/sponsors/Gold/Acme%20Labs--www.acme.example.png",
        )
        self.assertEqual(acme["website"], "https://www.acme.example")

    def test_rejects_non_web_urls(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            tier_dir = root / "sponsors" / "Bronze"
            tier_dir.mkdir(parents=True)
            (tier_dir / "Acme--bad:host.png").write_bytes(b"logo")

            with self.assertRaisesRegex(ValueError, "must be a hostname"):
                discover_sponsors(root / "sponsors")

    def test_discovers_avif_logo(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            tier_dir = root / "sponsors" / "Silver"
            tier_dir.mkdir(parents=True)
            (tier_dir / "SUNLU--www.sunlu.com.avif").write_bytes(b"avif")

            sponsors = discover_sponsors(root / "sponsors")

        sunlu = next(sponsor for sponsor in sponsors if sponsor["name"] == "SUNLU")
        self.assertEqual(sunlu["logo"], "/sponsors/Silver/SUNLU--www.sunlu.com.avif")
        self.assertEqual(sunlu["website"], "https://www.sunlu.com")

    def test_builds_a_static_preview_without_liquid_front_matter(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            (root / "index.html").write_text("---\n---\n<html>site</html>")
            (root / "apet_in_development_sponsors.html").write_text("<html>redirect</html>")
            (root / "CNAME").write_text("apet-team.me")
            (root / "sponsors" / "Gold").mkdir(parents=True)
            (root / "sponsors" / "Gold" / "Acme.png").write_bytes(b"logo")

            output = root / "_site"
            build_site(output, repo_root=root)

            html = (output / "index.html").read_text()
            manifest = (output / "sponsors.json").read_text()

        self.assertTrue(html.startswith("<html>"))
        self.assertIn('"name": "Acme"', manifest)


if __name__ == "__main__":
    unittest.main()
