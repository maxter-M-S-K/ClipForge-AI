from urllib.parse import urlparse

SUPPORTED_DOMAINS = {
    "youtube.com": "YouTube",
    "youtu.be": "YouTube",
    "tiktok.com": "TikTok",
    "facebook.com": "Facebook",
    "fb.watch": "Facebook",
    "instagram.com": "Instagram",
    "x.com": "X",
    "twitter.com": "X",
    "vimeo.com": "Vimeo",
}


def detect_platform(url: str) -> str | None:
    if not isinstance(url, str) or not url.strip():
        return None
    try:
        parsed = urlparse(url.strip())
        host = (parsed.hostname or "").lower().rstrip(".")
    except ValueError:
        return None
    if parsed.scheme not in ("http", "https"):
        return None
    for domain, platform in SUPPORTED_DOMAINS.items():
        if host == domain or host.endswith("." + domain):
            return platform
    return None


def validate_video_url(url: str) -> tuple[bool, str]:
    platform = detect_platform(url)
    if platform is None:
        return False, "Unsupported or invalid video URL."
    return True, platform
