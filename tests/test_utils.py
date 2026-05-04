import pytest
from pathlib import Path
from vidget.utils import sanitize_filename, read_urls_from_file, check_ffmpeg
import shutil
from unittest.mock import patch


def test_sanitize_filename_removes_illegal_chars():
    assert sanitize_filename('hello: world/foo\\bar') == 'hello world_foo_bar'


def test_sanitize_filename_preserves_normal():
    assert sanitize_filename('My Video (2024)') == 'My Video (2024)'


def test_sanitize_filename_trims_whitespace():
    assert sanitize_filename('  spaces  ') == 'spaces'


def test_read_urls_from_file(tmp_path):
    f = tmp_path / "urls.txt"
    f.write_text("https://youtube.com/watch?v=abc\n\nhttps://tiktok.com/@x/video/1\n# comment\n")
    urls = read_urls_from_file(str(f))
    assert urls == ["https://youtube.com/watch?v=abc", "https://tiktok.com/@x/video/1"]


def test_read_urls_from_file_missing(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_urls_from_file(str(tmp_path / "nonexistent.txt"))


def test_check_ffmpeg_returns_bool():
    result = check_ffmpeg()
    assert isinstance(result, bool)


def test_sanitize_filename_strips_leading_trailing_underscores():
    # A name starting with / should not produce a leading underscore
    assert sanitize_filename('/video') == 'video'
    assert sanitize_filename('video/') == 'video'


def test_sanitize_filename_empty_string():
    assert sanitize_filename('') == ''


def test_read_urls_from_file_empty(tmp_path):
    f = tmp_path / "empty.txt"
    f.write_text("# just a comment\n\n")
    assert read_urls_from_file(str(f)) == []


def test_check_ffmpeg_true_when_found():
    with patch('shutil.which', return_value='/usr/bin/ffmpeg'):
        assert check_ffmpeg() is True


def test_check_ffmpeg_false_when_not_found():
    with patch('shutil.which', return_value=None):
        assert check_ffmpeg() is False
