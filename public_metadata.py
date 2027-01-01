#!/usr/bin/env python3
"""Single-source public-site identity; no network calls or hosting changes."""
from html import escape
from urllib.parse import quote

from cache_bust import social_image_url

PUBLIC_ORIGIN = "https://semajhtims.com/meridian"
SOCIAL_IMAGE = social_image_url(PUBLIC_ORIGIN)
LICENSE_URL = PUBLIC_ORIGIN + "/LICENSE"


def site_url(path="/"):
    return PUBLIC_ORIGIN + "/" + path.lstrip("/")


def metadata_tags(title, description, path="/"):
    values = {
        "title": escape(title, quote=True),
        "description": escape(description, quote=True),
        "url": escape(site_url(path), quote=True),
        "image": escape(SOCIAL_IMAGE, quote=True),
        "license": escape(LICENSE_URL, quote=True),
    }
    tags = [
        '<meta name="description" content="{description}">',
        '<link rel="canonical" href="{url}">',
        '<link rel="license" href="{license}">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="Meridian">',
        '<meta property="og:title" content="{title}">',
        '<meta property="og:description" content="{description}">',
        '<meta property="og:url" content="{url}">',
        '<meta property="og:image" content="{image}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta property="og:image:alt" content="Meridian Today synthetic workspace preview">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="twitter:title" content="{title}">',
        '<meta name="twitter:description" content="{description}">',
        '<meta name="twitter:image" content="{image}">',
    ]
    return "\n".join(tag.format(**values) for tag in tags)


def inject_metadata(document, tags, source_name="public page"):
    """Insert one metadata block after head; replace any existing description."""
    import re
    if 'rel="canonical"' in document:
        raise ValueError(f"{source_name} already contains canonical metadata")
    document = re.sub(r'<meta name="description"[^>]*>\n?', "", document, count=1)
    if "<head>" not in document:
        raise ValueError(f"{source_name} has no head element")
    return document.replace("<head>", "<head>\n" + tags, 1)


def reader_metadata_path(relative_path):
    """Keep canonical URLs stable under /resources/ and encode guide filenames."""
    return "resources/" + quote(relative_path, safe="/.-_")
