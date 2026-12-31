"""Build the browser version of NXS-Go into build/web-site.

Needs the packages in web/requirements.txt. The built page loads its Python
runtime from pygame-web.github.io, so players need an internet connection.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "build" / "nxs-go"
SITE = ROOT / "build" / "web-site"


def replace_once(text: str, old: str, new: str) -> str:
    """Fail loudly if a new pygbag release changes the page this patches."""
    if text.count(old) != 1:
        raise SystemExit(f"pygbag page changed: expected one {old!r}, found {text.count(old)}")
    return text.replace(old, new)


def main() -> None:
    shutil.rmtree(APP, ignore_errors=True)
    shutil.rmtree(SITE, ignore_errors=True)
    APP.mkdir(parents=True)
    # Only what the game needs, so docs and tests are not shipped to players.
    for name in ("nxs_go.py", "nxs_go_ai.py", "web/main.py"):
        shutil.copy(ROOT / name, APP)
    shutil.copytree(ROOT / "assets" / "fonts", APP / "assets" / "fonts")

    subprocess.run(
        [sys.executable, "-m", "pygbag", "--build", "--ume_block", "0", "--title", "NXS-Go", str(APP)],
        check=True,
    )

    shutil.copytree(APP / "build" / "web", SITE)
    page = SITE / "index.html"
    html = page.read_text(encoding="utf-8")
    html = replace_once(html, 'style.background = "#7f7f7f"', 'style.background = "#0c0f16"')
    html = replace_once(html, "<body>", "<body>\n" + (ROOT / "web" / "page.html").read_text(encoding="utf-8"))
    page.write_text(html, encoding="utf-8")
    print(f"Built {SITE}")


if __name__ == "__main__":
    main()
