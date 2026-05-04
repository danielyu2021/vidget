import pytest
from vidget.downloader import build_ydl_opts
from unittest.mock import patch, MagicMock
import yt_dlp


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


def test_download_returns_true_on_success():
    mock_ydl = MagicMock()
    mock_ydl.__enter__ = MagicMock(return_value=mock_ydl)
    mock_ydl.__exit__ = MagicMock(return_value=False)
    with patch('yt_dlp.YoutubeDL', return_value=mock_ydl):
        from vidget.downloader import download
        result = download(url="https://example.com", output_dir=".", audio_only=False, subs=False, lang=None)
    assert result is True


def test_download_returns_false_on_download_error():
    mock_ydl = MagicMock()
    mock_ydl.__enter__ = MagicMock(return_value=mock_ydl)
    mock_ydl.__exit__ = MagicMock(return_value=False)
    mock_ydl.download.side_effect = yt_dlp.utils.DownloadError("network error")
    with patch('yt_dlp.YoutubeDL', return_value=mock_ydl):
        from vidget.downloader import download
        result = download(url="https://example.com", output_dir=".", audio_only=False, subs=False, lang=None)
    assert result is False


def test_download_returns_false_on_postprocessing_error():
    mock_ydl = MagicMock()
    mock_ydl.__enter__ = MagicMock(return_value=mock_ydl)
    mock_ydl.__exit__ = MagicMock(return_value=False)
    mock_ydl.download.side_effect = yt_dlp.utils.PostProcessingError("ffmpeg not found")
    with patch('yt_dlp.YoutubeDL', return_value=mock_ydl):
        from vidget.downloader import download
        result = download(url="https://example.com", output_dir=".", audio_only=True, subs=False, lang=None)
    assert result is False


def test_download_batch_counts_correctly():
    from vidget.downloader import download_batch
    call_results = [True, False, True]
    with patch('vidget.downloader.download', side_effect=call_results):
        success, failure = download_batch(
            urls=["url1", "url2", "url3"],
            output_dir=".",
            audio_only=False,
            subs=False,
            lang=None,
        )
    assert success == 2
    assert failure == 1
