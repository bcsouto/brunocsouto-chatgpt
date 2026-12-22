"""Limites comuns às rotas de leitura local do Coyote Photos."""
from pathlib import Path
import json
from PIL import Image

FORMATS = ("JPEG", "PNG", "WEBP")
MIB = 1024 * 1024


def check_path(path):
    path = Path(path)
    if any(part.is_symlink() or getattr(part, "is_junction", lambda: False)()
           for part in (path, *path.parents)):
        raise ValueError("Use a direct path without links or junctions")
    return path


def regular(path, maximum):
    path = check_path(path)
    if not path.is_file() or path.stat().st_size > maximum:
        raise ValueError("Expected a regular file within the size limit")
    return path


def report(path):
    cap = 4 * MIB
    with regular(path, cap).open("rb") as file:
        data = file.read(cap + 1)
    if len(data) > cap:
        raise ValueError("Report exceeds 4 MiB")
    record = json.loads(data.decode("utf-8"))
    if not isinstance(record, dict):
        raise ValueError("Expected a report object")
    return record


def open_image(path, *, png_only=False, maximum=160*MIB, pixels=32_000_000):
    path = regular(path, maximum)
    formats = ("PNG",) if png_only else FORMATS
    with path.open("rb") as stream:
        header = stream.read(25)
    if header.startswith(b"\x89PNG\r\n\x1a\n") and (len(header) < 25 or header[24] != 8):
        raise ValueError("Use 8-bit PNG images")
    im = Image.open(path, formats=formats)
    try:
        if (im.format not in formats or im.width * im.height > pixels
                or im.mode not in ("RGB", "L", "RGBA", "LA")
                or getattr(im, "n_frames", 1) != 1):
            raise ValueError("Use a supported, static image within the pixel limit")
        return im
    except Exception:
        im.close()
        raise
