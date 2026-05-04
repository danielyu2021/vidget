import sys
import click
from vidget.downloader import download, download_batch
from vidget.utils import read_urls_from_file, check_ffmpeg


@click.command()
@click.argument("url", required=False)
@click.option("-o", "--output", "output_dir", default=".", show_default=True,
              help="Directory to save downloaded files.")
@click.option("--audio", is_flag=True, default=False,
              help="Extract audio only as mp3.")
@click.option("--subs", is_flag=True, default=False,
              help="Download subtitles alongside video.")
@click.option("--lang", default=None,
              help="Subtitle language code (e.g. zh, en). Default: en and zh.")
@click.option("--batch", "batch_file", default=None,
              type=click.Path(exists=True, dir_okay=False),
              help="Text file with one URL per line for batch download.")
def main(url, output_dir, audio, subs, lang, batch_file):
    """vidget — download videos from YouTube, TikTok and more."""
    if not url and not batch_file:
        raise click.UsageError("Provide a URL or use --batch <file>.")

    # ffmpeg warning for video downloads
    if not audio and not check_ffmpeg():
        click.echo(
            "Warning: ffmpeg not found. High-quality video (bestvideo+bestaudio) requires "
            "ffmpeg to merge streams. Install ffmpeg or use --audio for audio-only download.",
            err=True,
        )

    if batch_file:
        urls = read_urls_from_file(batch_file)
        click.echo(f"Batch mode: {len(urls)} URLs")
        success, failure = download_batch(
            urls=urls,
            output_dir=output_dir,
            audio_only=audio,
            subs=subs,
            lang=lang,
        )
        click.echo(f"\nDone: {success} succeeded, {failure} failed.")
        if failure:
            sys.exit(1)
    else:
        click.echo(f"Downloading: {url}")
        ok = download(
            url=url,
            output_dir=output_dir,
            audio_only=audio,
            subs=subs,
            lang=lang,
        )
        if not ok:
            sys.exit(1)
