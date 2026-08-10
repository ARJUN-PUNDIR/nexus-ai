"""
Pytest configuration and environment setup
Dynamically resolves site-packages for symlinked virtual environments without hardcoding user paths.
"""

import sys
import site
from pathlib import Path


def _resolve_venv_site_packages():
    """Dynamically locates real site-packages directory from pyvenv.cfg if virtualenv is cloned."""
    cfg_file = Path(sys.prefix) / "pyvenv.cfg"
    if cfg_file.exists():
        try:
            for line in cfg_file.read_text().splitlines():
                if "-m venv" in line:
                    target_env = line.split("-m venv")[-1].strip()
                    sp = (
                        Path(target_env)
                        / "lib"
                        / f"python{sys.version_info.major}.{sys.version_info.minor}"
                        / "site-packages"
                    )
                    if sp.exists() and str(sp) not in sys.path:
                        sys.path.insert(0, str(sp))
        except Exception:
            pass


_resolve_venv_site_packages()
