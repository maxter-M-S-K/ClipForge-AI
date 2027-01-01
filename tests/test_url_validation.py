from clipforge.core.url_validation import detect_platform, validate_video_url


def test_youtube_url():
    assert detect_platform("https://www.youtube.com/watch?v=example") == "YouTube"


def test_tiktok_url():
    assert detect_platform("https://www.tiktok.com/@user/video/123") == "TikTok"


def test_instagram_url():
    assert detect_platform("https://www.instagram.com/reel/example/") == "Instagram"


def test_unknown_domain():
    valid, _ = validate_video_url("https://example.com/video")
    assert valid is False


def test_invalid_scheme():
    assert detect_platform("ftp://youtube.com/video") is None
