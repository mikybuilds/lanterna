"""The Lanterna app on a fixed page (GitHub Pages), so the address to open on the phone stays the same.

    python tools/phone_app_site.py <folder>

Copies the app's own files (src/lanterna/phone_app) into the folder and writes strings.json, the app's words in
every language of Lanterna (on the computer phoneapp serves the same file). Nothing else goes there: no chats,
keys or addresses. The app finds the computer by the code, through ntfy, as it does from the tunnel's address.
The folder is what goes to the app-test/ folder of the gh-pages branch (phoneapp.SITE).
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lanterna import phoneapp  # noqa: E402


def build(out: Path) -> list[str]:
    out.mkdir(parents=True, exist_ok=True)
    names = []
    for p in sorted(phoneapp.APP_DIR.iterdir()):
        if p.is_file() and p.name != "strings.json":
            shutil.copyfile(p, out / p.name)
            names.append(p.name)
    (out / "strings.json").write_text(json.dumps(phoneapp.words(), ensure_ascii=False, separators=(",", ":")),
                                      "utf-8")
    return names + ["strings.json"]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print("\n".join(build(Path(sys.argv[1]))))
