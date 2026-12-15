"""Check the public page and assemble the GitHub Pages build.   python scripts/validate_site.py [--build-dir .build]

Fails on: missing local files, images without alt text, duplicate ids, video tags, raw data or video files,
external scripts/styles, personal identifiers (e-mail addresses), and replays that are not animated WebP."""
from __future__ import annotations

import argparse
import re
import shutil
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
BLOCKED = {".mp4", ".mov", ".webm", ".avi", ".mkv", ".csv", ".gz", ".pkl", ".npy", ".npz", ".zip", ".log", ".parquet"}
PUBLIC = ["index.html", "MEDIA_NOTICE.md", ".nojekyll", "static"]
MAX_MB = 6.0


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.local, self.external, self.media = set(), [], [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        assert tag not in {"video", "source", "iframe"}, f"<{tag}> not allowed; use animated WebP"
        if "id" in a:
            assert a["id"] not in self.ids, f"duplicate id: {a['id']}"
            self.ids.add(a["id"])
        if tag == "img":
            assert a.get("alt", "").strip(), f"image without alt text: {a.get('src')}"
        for key in ("src", "href"):
            v = a.get(key)
            if not v or v.startswith("#"):
                continue
            u = urlsplit(v)
            if u.scheme in {"http", "https"}:
                assert tag == "a", f"external resource loaded by <{tag}>: {v}"
                self.external.append(v)
            else:
                assert u.scheme == "", f"unexpected link scheme: {v}"
                self.local.append(unquote(u.path))
                if tag == "img" and v.endswith(".webp"):
                    self.media.append(unquote(u.path))


def webp_frames(path: Path) -> int:
    data = path.read_bytes()
    assert data[:4] == b"RIFF" and data[8:12] == b"WEBP", f"not a WebP file: {path.name}"
    off, n = 12, 0
    while off + 8 <= len(data):
        tag, size = data[off:off + 4], int.from_bytes(data[off + 4:off + 8], "little")
        n += tag == b"ANMF"
        off += 8 + size + (size % 2)
    return n


def validate() -> None:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", html), "e-mail address in page"
    assert "{{" not in html, "unresolved placeholder"
    p = Page()
    p.feed(html)
    for target in ("problem", "unveil", "findings", "exchanges", "replays", "strong", "scope", "credits"):
        assert target in p.ids, f"missing section: #{target}"
    for f in p.local:
        assert (ROOT / f).is_file(), f"missing file: {f}"
    for f in p.media:
        assert webp_frames(ROOT / f) > 1, f"replay is not animated: {f}"
    for f in (ROOT / "static").rglob("*"):
        if f.is_file():
            assert f.suffix.lower() not in BLOCKED, f"blocked file type in public tree: {f.name}"
            assert f.stat().st_size < MAX_MB * 2**20, f"file over {MAX_MB} MB: {f.name}"
    print(f"ok: {len(p.local)} local links, {len(p.media)} replays, {len(p.external)} outbound links")


def build(out: Path) -> None:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for name in PUBLIC:
        src = ROOT / name
        (shutil.copytree if src.is_dir() else shutil.copy2)(src, out / name)
    print(f"built: {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--build-dir", type=Path)
    a = ap.parse_args()
    validate()
    if a.build_dir:
        build(a.build_dir if a.build_dir.is_absolute() else ROOT / a.build_dir)
