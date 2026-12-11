# Reading Traffic Intent from Above

Static case-study page: how road users share space, and what drone trajectories reveal about yielding, commitment
and lane changes. Preliminary analysis, not a paper.

- `index.html`: the page; `static/css/site.css` holds page-specific styles on top of the template.
- `static/media/`: animated WebP replays and key-frame PNGs; `static/figures/`: summary figures.
- `scripts/validate_site.py`: checks links, alt text, media and file types, then assembles `.build/`.
- `.github/workflows/pages.yml`: validates and deploys to GitHub Pages on every push to `main`.

Local preview: `python -m http.server 8000`, then open http://localhost:8000.

Credits and terms: see the page footer and `MEDIA_NOTICE.md`.
