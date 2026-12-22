#!/usr/bin/env python3
"""Build the static APET site and its sponsor manifest."""

import argparse
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote, urlparse


ROOT = Path(__file__).resolve().parents[1]
TIERS = ("Main Sponsor", "Gold", "Silver", "Bronze")
IMAGE_SUFFIXES = {".avif", ".jpg", ".jpeg", ".png", ".svg", ".webp"}
DEFAULT_SPONSORS = (
    {
        "name": "SimScale",
        "tier": "Gold",
        "website": "https://www.simscale.com/",
        "tagline": "Cloud-Native Engineering Simulation",
        "description": (
            "Empowering APET with cloud-native CFD and structural simulation "
            "to optimize wing aerodynamics, airframe stability, and flight performance."
        ),
    },
    {
        "name": "SUNLU",
        "tier": "Silver",
        "website": "https://www.sunlu.com/",
        "tagline": "3D Printing Materials & Additive Tech",
        "description": (
            "Supporting APET's rapid prototyping workflow with high-precision "
            "3D printing filaments and additive manufacturing solutions for UAV components."
        ),
    },
)


def _website_from_stem(stem):
    parts = stem.split("--", maxsplit=1)
    if len(parts) == 1:
        return None

    host = parts[1]
    parsed = urlparse("https://" + host)
    if (
        not re.fullmatch(r"[A-Za-z0-9.-]+(?::[0-9]{1,5})?", host)
        or not parsed.hostname
        or parsed.path not in {"", "/"}
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError(f"{stem}: website suffix must be a hostname such as www.example.com")
    return "https://" + host


def discover_sponsors(sponsors_dir):
    sponsors_dir = Path(sponsors_dir)
    sponsors = [dict(sponsor, logo=None) for sponsor in DEFAULT_SPONSORS]
    sponsors_by_key = {
        (sponsor["tier"], sponsor["name"].casefold()): sponsor for sponsor in sponsors
    }
    seen = set()

    for tier in TIERS:
        tier_dir = sponsors_dir / tier
        if not tier_dir.is_dir():
            continue

        for image in sorted(tier_dir.iterdir(), key=lambda path: path.name.casefold()):
            if not image.is_file() or image.suffix.casefold() not in IMAGE_SUFFIXES:
                continue

            name = image.stem.split("--", maxsplit=1)[0]
            key = (tier, name.casefold())
            if key in seen:
                raise ValueError(f"{tier_dir}: multiple logo files found for {name}")
            seen.add(key)

            website = _website_from_stem(image.stem)
            logo_path = "/" + quote(image.relative_to(sponsors_dir.parent).as_posix(), safe="/")
            sponsor = sponsors_by_key.get(key)
            if sponsor is None:
                sponsor = {
                    "name": name,
                    "tier": tier,
                    "website": website,
                    "tagline": "",
                    "description": "",
                    "logo": logo_path,
                }
                sponsors.append(sponsor)
                sponsors_by_key[key] = sponsor
            else:
                sponsor["logo"] = logo_path
                if website:
                    sponsor["website"] = website

    return [
        sponsor
        for tier in TIERS
        for sponsor in sponsors
        if sponsor["tier"] == tier
    ]


def build_site(output_dir, repo_root=ROOT):
    repo_root = Path(repo_root).resolve()
    output_dir = Path(output_dir).resolve()
    if output_dir == repo_root:
        raise ValueError("output directory must not be the repository root")

    output_dir.mkdir(parents=True, exist_ok=True)
    index = (repo_root / "index.html").read_text(encoding="utf-8")
    if index.startswith("---\n"):
        index = index.split("---", maxsplit=2)[2].lstrip("\r\n")
    (output_dir / "index.html").write_text(index, encoding="utf-8")

    for filename in ("apet_in_development_sponsors.html", "CNAME"):
        source = repo_root / filename
        if source.is_file():
            shutil.copy2(source, output_dir / filename)
        elif filename == "CNAME":
            (output_dir / filename).unlink(missing_ok=True)

    sponsors_dir = repo_root / "sponsors"
    if sponsors_dir.is_dir():
        shutil.copytree(sponsors_dir, output_dir / "sponsors", dirs_exist_ok=True)

    manifest = discover_sponsors(sponsors_dir)
    (output_dir / "sponsors.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "_site")
    args = parser.parse_args()
    build_site(args.output)


if __name__ == "__main__":
    main()
