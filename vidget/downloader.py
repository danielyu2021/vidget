import os
import sys
from typing import Optional
import yt_dlp


def build_ydl_opts(
    output_dir: str,
    audio_only: bool,
    subs: bool,
    lang: Optional[str],
) -> dict:
    """Build yt-dlp options dict based on download parameters."""
    opts: dict = {
        "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
        "merge_output_format": "mp4",
        "noplaylist": True,
        "cookiesfrombrowser": ("chrome",),
        "js_runtimes": {"node": {}},
        "remote_components": ("ejs:github",),
    }

    if audio_only:
        opts["format"] = "bestaudio/best"
        opts["postprocessors"] = [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ]
    else:
        # Prefer H.264 (avc1) for broad compatibility (e.g. QuickTime, iOS).
        # Falls back to best VP9/AV1 if no H.264 is available.
        opts["format"] = "bestvideo[vcodec^=avc1]+bestaudio/bestvideo+bestaudio/best"

    if subs:
        opts["writesubtitles"] = True
        opts["writeautomaticsub"] = True
        opts["subtitleslangs"] = [lang] if lang else ["en", "zh"]
        opts["subtitlesformat"] = "srt/vtt/best"

    return opts


def _make_progress_hook():
    """Return a yt-dlp progress hook that prints download progress."""
    def hook(d: dict):
        if d["status"] == "downloading":
            filename = os.path.basename(d.get("filename", ""))
            downloaded = d.get("_downloaded_bytes_str", "?")
            total = d.get("_total_bytes_str") or d.get("_total_bytes_estimate_str", "?")
            speed = d.get("_speed_str", "?")
            eta = d.get("_eta_str", "?")
            print(
                f"\r  {filename[:40]:<40} {downloaded:>8}/{total:<8} @ {speed:>10}  ETA {eta}",
                end="",
                flush=True,
            )
        elif d["status"] == "finished":
            print()  # newline after progress line
        elif d["status"] == "error":
            print()
    return hook


def download(url: str, output_dir: str, audio_only: bool, subs: bool, lang: Optional[str]) -> bool:
    """Download a single URL. Returns True on success, False on failure."""
    opts = build_ydl_opts(output_dir=output_dir, audio_only=audio_only, subs=subs, lang=lang)
    opts["progress_hooks"] = [_make_progress_hook()]

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
        return True
    except yt_dlp.utils.YoutubeDLError as e:
        print(f"\n  Error: {e}", file=sys.stderr)
        return False


def download_batch(
    urls: list[str],
    output_dir: str,
    audio_only: bool,
    subs: bool,
    lang: Optional[str],
) -> tuple[int, int]:
    """Download a list of URLs. Returns (success_count, failure_count)."""
    success = 0
    failure = 0
    for i, url in enumerate(urls, 1):
        print(f"\n[{i}/{len(urls)}] {url}")
        ok = download(url=url, output_dir=output_dir, audio_only=audio_only, subs=subs, lang=lang)
        if ok:
            success += 1
        else:
            failure += 1
    return success, failure
