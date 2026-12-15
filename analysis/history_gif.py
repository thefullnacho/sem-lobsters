"""Export a short, looping version of the offline explorer using headless Chrome."""

import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

out = Path(__file__).resolve().parents[1] / "notes/geometry/history"
images = []
delays = []
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    page = (out / "forest.html").as_uri()
    for i in range(26):
        n = min(i + 7, 26)
        query = f"?n={n}&capture" + (f"&walk={i - 20}" if i >= 20 else "")
        img = d / "frame.png"
        img.unlink(missing_ok=True)
        subprocess.run(
            [
                os.environ.get("CHROME", "google-chrome"),
                "--headless",
                "--disable-gpu",
                "--disable-background-networking",
                "--disable-dev-shm-usage",
                "--no-first-run",
                "--hide-scrollbars",
                "--window-size=1080,790",
                f"--user-data-dir={d}/profile",
                f"--screenshot={img}",
                page + query,
            ],
            check=True,
            stderr=subprocess.DEVNULL,
        )
        with Image.open(img) as im:
            assert im.size == (1080, 790)
            images.append(im.convert("RGB"))
        delays.append(3600 if i == 25 else 2400 if i in [0, 8, 14, 19, 20] else 1460)
images[0].save(
    out / "forest.gif",
    save_all=True,
    append_images=images[1:],
    duration=delays,
    loop=0,
    optimize=True,
)
with Image.open(out / "forest.gif") as gif:
    assert gif.n_frames == len(images)
