# apet-pt

## Sponsor logos

Sponsor cards are generated from image files in `sponsors/<Tier>/` when GitHub
Pages builds this site. Supported image formats are SVG, PNG, JPG/JPEG, and
WebP. Use one image per sponsor and name it like
`Sponsor Name--www.sponsor.example.png`; the text before `--` is displayed as
the sponsor name, and the domain after it becomes the HTTPS website link.
Without a `--domain` suffix, the card has no external link.

The existing SimScale and SUNLU cards remain listed with their current website
links. Add their real logo files as `SimScale--www.simscale.com.<extension>` in
`sponsors/Gold/` and `SUNLU--www.sunlu.com.<extension>` in `sponsors/Silver/`;
the uploaded logos will replace their text wordmarks automatically. Add a logo
to the matching Main Sponsor, Gold, Silver, or Bronze directory and push it to
the `main` branch to publish it.

The Python builder can create a local preview site with
`python3 scripts/build_site.py --output _site`; serve `_site` over HTTP to test
the sponsor catalog. The email link is `apet@alunos.evora.pt`.