"""Split by unique file content before batching. Never modify source data."""
from hashlib import sha256
from random import Random
from PIL import Image


def split_images(root, seed=42):
    groups = sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith('.'))
    if len(groups) != 2:
        raise ValueError("Expected two class directories")
    seen = {}
    parts = dict(train=[], validation=[], test=[])
    rng = Random(seed)
    for label, folder in enumerate(groups):
        rows = []
        for path in sorted(folder.iterdir()):
            if not path.is_file():
                continue
            try:
                with Image.open(path) as img:
                    if img.format not in ('JPEG', 'PNG', 'BMP'):
                        continue
                    img.load()
            except (OSError, ValueError):
                continue
            key = sha256(path.read_bytes()).digest()
            if key in seen:
                if seen[key] != label:
                    raise ValueError(f"Conflicting labels for {path} and another file")
                continue
            seen[key] = label
            rows.append((str(path), label))
        if len(rows) < 4:
            raise ValueError(f"Need at least four distinct images in {folder}")
        rng.shuffle(rows)
        ntest = max(1, round(len(rows)*.1))
        end = ntest + max(1, round(len(rows)*.2))
        parts['test'].extend(rows[:ntest])
        parts['validation'].extend(rows[ntest:end])
        parts['train'].extend(rows[end:])
    return parts, [p.name for p in groups]
