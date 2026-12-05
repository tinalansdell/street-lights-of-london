"""Build the self-contained companion guide for GitHub Pages."""
import argparse
import base64
import html
import io
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE_LINK = re.compile(r"[-+] \[([^\]]+)\]\((https?://[^\s]+)\)")


def esc(value):
    return html.escape(value, quote=True)


def slug(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower().replace("&", "and")).strip("-")


def links_for(block, borough):
    links = []
    for line in block.splitlines():
        match = SOURCE_LINK.fullmatch(line)
        if match is None:
            raise ValueError(f"Invalid source for {borough}: {line}")
        label, url = match.groups()
        links.append(f'<a href="{esc(url)}">{esc(label)}</a>')
    return links


def gallery(photos, directory):
    from PIL import Image, ImageOps

    if not 1 <= len(photos) <= 2:
        raise ValueError("An illustrated entry must contain one or two photos")
    figures = []
    for photo in photos:
        with Image.open(directory / photo["file"]) as original:
            image = ImageOps.exif_transpose(original)
            image.thumbnail((1050, 1050), Image.Resampling.LANCZOS)
            buffer = io.BytesIO()
            image.save(buffer, format="WEBP", quality=84, method=5)
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
        caption = esc(photo["description"])
        if "credit" in photo:
            credit = esc(photo["credit"])
            if "license_url" in photo:
                credit = credit.removesuffix(" · CC BY-SA 2.0")
            source = f'<a href="{esc(photo["url"])}">{credit}</a>'
            if "license_url" in photo:
                source += f' · <a href="{esc(photo["license_url"])}">CC BY-SA 2.0</a>'
            caption += f'<span>{source}</span>'
        figures.append(
            f'<figure><img src="data:image/webp;base64,{encoded}" loading="lazy" decoding="async" '
            f'width="{image.width}" height="{image.height}" alt="{esc(photo["description"])}">'
            f'<figcaption>{caption}</figcaption></figure>'
        )
    return '<div class="gallery">' + "".join(figures) + "</div>"


def build(output, photo_dir=None, repo_url=None):
    photos = json.loads((ROOT / "photos.json").read_text(encoding="utf-8"))
    content = (ROOT / "guide.md").read_text(encoding="utf-8")
    sections = re.split(r"\n## ", content)[1:]
    if len(sections) != 33:
        raise ValueError("Expected 33 borough and City of London entries")
    seen = set()
    index, articles = [], []
    for section in sections:
        borough, body = section.strip().split("\n\n", 1)
        headline, *blocks = body.split("\n\n")
        if not headline.startswith("### "):
            raise ValueError(f"Missing headline for {borough}")
        section_id = slug(borough)
        if section_id in seen:
            raise ValueError(f"Duplicate area {borough}")
        seen.add(section_id)
        index.append(f'<li><a href="#{section_id}">{esc(borough)}</a></li>')
        markup = [
            f'<article class="story" id="{section_id}" aria-labelledby="{section_id}-heading">',
            f'<p class="borough">{esc(borough)}</p>',
            f'<h3 id="{section_id}-heading">{esc(headline[4:])}</h3>',
        ]
        if blocks[0].startswith("*") and blocks[0].endswith("*"):
            markup.append(f'<p class="place">{esc(blocks.pop(0)[1:-1])}</p>')
        if photo_dir is not None:
            markup.append(gallery(photos[section_id], photo_dir))
        for block in blocks:
            if block.startswith("- ["):
                links = links_for(block, borough)
                markup.append('<p class="sources">' + " ".join(links) + "</p>")
            elif block.startswith("+ ["):
                links = links_for(block, borough)
                markup.append('<aside class="archive-views" aria-label="More archive photographs">'
                              '<strong>More archive photographs</strong><ul>'
                              + "".join(f"<li>{link}</li>" for link in links) + "</ul></aside>")
            else:
                markup.append(f'<p class="copy">{esc(block)}</p>')
        articles.append("\n".join([*markup, "</article>"]))

    page = (ROOT / "page.html").read_text(encoding="utf-8")
    replacements = {
        "styles": (ROOT / "guide.css").read_text(encoding="utf-8"),
        "script": (ROOT / "guide.js").read_text(encoding="utf-8"),
        "index": "\n".join(index),
        "stories": "\n".join(articles),
        "story-layout": " stories-grid--illustrated" if photo_dir is not None else "",
        "repo-attributes": f'href="{esc(repo_url)}"' if repo_url else "hidden",
    }
    for marker, value in replacements.items():
        page = page.replace(f"<!-- {marker} -->", value)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "docs/index.html")
    parser.add_argument("--photo-dir", type=Path, help="Build a private illustrated copy from approved poster originals")
    parser.add_argument("--repo-url", help="Optional HTTPS URL of the guide repository on GitHub")
    args = parser.parse_args()
    if args.repo_url and not re.fullmatch(r"https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9_.-]+/?", args.repo_url):
        parser.error("Use a repository URL such as https://github.com/owner/repository")
    if args.photo_dir and args.output.resolve().is_relative_to((ROOT / "docs").resolve()):
        parser.error("Use --output outside docs for the private illustrated copy")
    build(args.output, args.photo_dir, args.repo_url)
