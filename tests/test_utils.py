import pytest
from pathlib import Path
from vidget.utils import sanitize_filename, read_urls_from_file, check_ffmpeg
import shutil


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
