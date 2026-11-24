"""Exercise the installer with a bad download without touching Blender."""

import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def test_bad_download_leaves_existing_installer_file_alone(tmp_path: Path) -> None:
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    installer = scripts / "install_blender_addon.sh"
    shutil.copyfile(ROOT / "scripts" / installer.name, installer)
    cache = tmp_path / "tmp" / "blender-addon" / "blender_mcp.py"
    cache.parent.mkdir(parents=True)
    cache.write_bytes(b"previous download")
    curl = tmp_path / "curl"
    curl.write_text('#!/bin/bash\nprintf "wrong payload" > "${@: -1}"\n')
    curl.chmod(0o755)

    result = subprocess.run(
        ["bash", str(installer)],
        env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"},
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode != 0
    assert "SHA-256" in result.stderr
    assert cache.read_bytes() == b"previous download"
    assert list(cache.parent.iterdir()) == [cache]
