#!/usr/bin/env python3
"""Cut a batched release by compiling changelog.d/ fragments and bumping version.

Usage:
    uv run python scripts/cut_release.py 0.26.0
"""

import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHANGELOG = ROOT / "CHANGELOG.md"
CHANGELOG_DIR = ROOT / "changelog.d"
PYPROJECT = ROOT / "pyproject.toml"
CITATION = ROOT / "CITATION.cff"
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def main() -> int:
    if len(sys.argv) != 2 or not SEMVER.match(sys.argv[1]):
        print("Usage: uv run python scripts/cut_release.py <X.Y.Z>", file=sys.stderr)
        return 2

    new_version = sys.argv[1]
    fragments = sorted(
        p for p in CHANGELOG_DIR.glob("*.md") if p.name.lower() != "readme.md"
    )
    if not fragments:
        print("No fragments found in changelog.d/.", file=sys.stderr)
        return 1

    bullets = []
    for path in fragments:
        text = path.read_text(encoding="utf-8").strip()
        if text:
            bullets.append(text)

    today = datetime.now(tz=UTC).date().isoformat()
    header = f"## {new_version} - {today}\n\n" + "\n".join(bullets) + "\n\n"
    CHANGELOG.write_text(
        header + CHANGELOG.read_text(encoding="utf-8"), encoding="utf-8"
    )

    pyproject_text = PYPROJECT.read_text(encoding="utf-8")
    updated_pyproject, count = re.subn(
        r'^version = "[^"]+"',
        f'version = "{new_version}"',
        pyproject_text,
        count=1,
        flags=re.MULTILINE,
    )
    if count != 1:
        print("Could not locate version line in pyproject.toml.", file=sys.stderr)
        return 1
    PYPROJECT.write_text(updated_pyproject, encoding="utf-8")

    if CITATION.is_file():
        citation_text = CITATION.read_text(encoding="utf-8")
        citation_text = re.sub(
            r"^version: .+$",
            f"version: {new_version}",
            citation_text,
            count=1,
            flags=re.MULTILINE,
        )
        citation_text = re.sub(
            r'^date-released: "[^"]+"$',
            f'date-released: "{today}"',
            citation_text,
            count=1,
            flags=re.MULTILINE,
        )
        CITATION.write_text(citation_text, encoding="utf-8")

    for path in fragments:
        path.unlink()

    subprocess.run(["uv", "lock"], cwd=ROOT, check=True)
    print(f"Prepared release {new_version} from {len(fragments)} changelog fragments.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
