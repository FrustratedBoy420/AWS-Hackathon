"""Package the committed application without Git history, local data or model files."""
from __future__ import annotations

import argparse
import io
import shutil
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INCLUDE = (
    "deploy/README.md", "deploy/constraints.txt", "deploy/install.py", "deploy/miraaz.service",
    "scripts/launch.py", "scripts/check_recording.py", "scripts/fetch_models.py",
    "server/*.py", "server/recipe.typ", "web/*.js", "web/*.css", "web/index.html",
    "web/*.svg", "web/recipe-terms.json", "web/kitchen/*.webp", "web/fonts/*.woff2",
    "web/fonts/*-LICENSE.txt", "fixtures/halwa.json", "references/contracts/proposal.schema.json",
    "requirements.txt",
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    git = shutil.which("git")
    if not git:
        parser.error("Git is required to package a checkout.")
    bundle = subprocess.check_output(  # noqa: S603
        [git, "archive", "--prefix=Miraaz/", "--format=zip", "HEAD", *INCLUDE], cwd=ROOT)
    with zipfile.ZipFile(io.BytesIO(bundle)) as archive:
        files = [name for name in archive.namelist() if not name.endswith("/")]
        if archive.testzip() or "Miraaz/deploy/install.py" not in files:
            raise SystemExit("Release archive verification failed.")
    with args.output.open("xb") as output:
        output.write(bundle)
    print(f"{len(files)} files packaged from HEAD in {args.output}")


if __name__ == "__main__":
    main()
