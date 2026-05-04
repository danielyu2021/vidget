import pytest
from click.testing import CliRunner
from unittest.mock import patch, MagicMock
from vidget.cli import main


@pytest.fixture
def runner():
    return CliRunner()


def test_no_url_no_batch_shows_help(runner):
    result = runner.invoke(main, [])
    assert result.exit_code != 0
    assert "Error" in result.output or "Usage" in result.output


def test_url_calls_download(runner):
    with patch("vidget.cli.check_ffmpeg", return_value=True), \
         patch("vidget.cli.download", return_value=True) as mock_dl:
        result = runner.invoke(main, ["https://youtube.com/watch?v=abc"])
        assert result.exit_code == 0
        mock_dl.assert_called_once_with(
            url="https://youtube.com/watch?v=abc",
            output_dir=".",
            audio_only=False,
            subs=False,
            lang=None,
        )


def test_audio_flag_passed_to_download(runner):
    with patch("vidget.cli.check_ffmpeg", return_value=True), \
         patch("vidget.cli.download", return_value=True) as mock_dl:
        result = runner.invoke(main, ["https://youtube.com/watch?v=abc", "--audio"])
        assert result.exit_code == 0
        assert mock_dl.call_args.kwargs["audio_only"] is True


def test_subs_flag_passed_to_download(runner):
    with patch("vidget.cli.check_ffmpeg", return_value=True), \
         patch("vidget.cli.download", return_value=True) as mock_dl:
        result = runner.invoke(main, ["https://youtube.com/watch?v=abc", "--subs", "--lang", "zh"])
        assert result.exit_code == 0
        assert mock_dl.call_args.kwargs["subs"] is True
        assert mock_dl.call_args.kwargs["lang"] == "zh"


def test_output_dir_passed_to_download(runner, tmp_path):
    with patch("vidget.cli.check_ffmpeg", return_value=True), \
         patch("vidget.cli.download", return_value=True) as mock_dl:
        result = runner.invoke(main, ["https://youtube.com/watch?v=abc", "-o", str(tmp_path)])
        assert result.exit_code == 0
        assert mock_dl.call_args.kwargs["output_dir"] == str(tmp_path)


def test_batch_calls_download_batch(runner, tmp_path):
    url_file = tmp_path / "urls.txt"
    url_file.write_text("https://youtube.com/watch?v=abc\nhttps://youtube.com/watch?v=def\n")
    with patch("vidget.cli.check_ffmpeg", return_value=True), \
         patch("vidget.cli.download_batch", return_value=(2, 0)) as mock_batch:
        result = runner.invoke(main, ["--batch", str(url_file)])
        assert result.exit_code == 0
        mock_batch.assert_called_once()
        assert "2 succeeded" in result.output


def test_ffmpeg_missing_warns_on_video_download(runner):
    with patch("vidget.cli.check_ffmpeg", return_value=False), \
         patch("vidget.cli.download", return_value=True):
        result = runner.invoke(main, ["https://youtube.com/watch?v=abc"])
        assert "ffmpeg" in result.output.lower()


def test_download_failure_exits_nonzero(runner):
    with patch("vidget.cli.check_ffmpeg", return_value=True), \
         patch("vidget.cli.download", return_value=False):
        result = runner.invoke(main, ["https://youtube.com/watch?v=abc"])
        assert result.exit_code != 0


def test_batch_failure_exits_nonzero(runner, tmp_path):
    url_file = tmp_path / "urls.txt"
    url_file.write_text("https://youtube.com/watch?v=abc\nhttps://youtube.com/watch?v=def\n")
    with patch("vidget.cli.check_ffmpeg", return_value=True), \
         patch("vidget.cli.download_batch", return_value=(1, 1)):
        result = runner.invoke(main, ["--batch", str(url_file)])
        assert result.exit_code != 0
        assert "1 succeeded" in result.output
        assert "1 failed" in result.output


def test_lang_without_subs_is_accepted(runner):
    with patch("vidget.cli.check_ffmpeg", return_value=True), \
         patch("vidget.cli.download", return_value=True) as mock_dl:
        result = runner.invoke(main, ["https://youtube.com/watch?v=abc", "--lang", "zh"])
        assert result.exit_code == 0
        assert mock_dl.call_args.kwargs["lang"] == "zh"
        assert mock_dl.call_args.kwargs["subs"] is False


def test_batch_audio_flag_forwarded(runner, tmp_path):
    url_file = tmp_path / "urls.txt"
    url_file.write_text("https://youtube.com/watch?v=abc\n")
    with patch("vidget.cli.check_ffmpeg", return_value=True), \
         patch("vidget.cli.download_batch", return_value=(1, 0)) as mock_batch:
        result = runner.invoke(main, ["--batch", str(url_file), "--audio"])
        assert result.exit_code == 0
        assert mock_batch.call_args.kwargs["audio_only"] is True
