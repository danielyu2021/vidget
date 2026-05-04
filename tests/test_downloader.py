import pytest
from vidget.downloader import build_ydl_opts


def test_default_opts_video_format():
    opts = build_ydl_opts(output_dir=".", audio_only=False, subs=False, lang=None)
    assert opts["format"] == "bestvideo+bestaudio/best"


def test_default_opts_merge_format():
    opts = build_ydl_opts(output_dir=".", audio_only=False, subs=False, lang=None)
    assert opts["merge_output_format"] == "mp4"


def test_audio_only_opts():
    opts = build_ydl_opts(output_dir=".", audio_only=True, subs=False, lang=None)
    assert opts["format"] == "bestaudio/best"
    pp = opts["postprocessors"]
    assert any(p["key"] == "FFmpegExtractAudio" for p in pp)
    audio_pp = next(p for p in pp if p["key"] == "FFmpegExtractAudio")
    assert audio_pp["preferredcodec"] == "mp3"
    assert audio_pp["preferredquality"] == "192"


def test_subs_opts_default_lang():
    opts = build_ydl_opts(output_dir=".", audio_only=False, subs=True, lang=None)
    assert opts["writesubtitles"] is True
    assert opts["writeautomaticsub"] is True
    assert opts["subtitleslangs"] == ["en", "zh"]


def test_subs_opts_specific_lang():
    opts = build_ydl_opts(output_dir=".", audio_only=False, subs=True, lang="zh")
    assert opts["subtitleslangs"] == ["zh"]


def test_output_template_uses_output_dir():
    opts = build_ydl_opts(output_dir="/tmp/videos", audio_only=False, subs=False, lang=None)
    assert opts["outtmpl"].startswith("/tmp/videos/")
