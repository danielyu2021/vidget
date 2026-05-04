import re
import shutil
from pathlib import Path


def sanitize_filename(name: str) -> str:
    """Remove characters illegal in filenames and trim whitespace."""
    name = name.strip()
    name = re.sub(r'[/\\]', '_', name)
    name = re.sub(r'[:<>"|?*]', '', name)
    name = re.sub(r'\s+', ' ', name)
    return name.strip('_').strip()


def read_urls_from_file(path: str) -> list[str]:
    """Read URLs from a text file, one per line. Skip blank lines and comments."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"URL file not found: {path}")
    urls = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            urls.append(line)
    return urls


def check_ffmpeg() -> bool:
    """Return True if ffmpeg is available on PATH."""
    return shutil.which("ffmpeg") is not None
