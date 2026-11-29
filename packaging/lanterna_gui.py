"""Entry point for the Windows build (PyInstaller)."""
import os
import sys

# Lanterna's own code sits next to the program as .py files (packaging/hooks/hook-lanterna.py); Python keeps their
# compiled form in Lanterna's data folder (the program's folder may be read-only), so starting stays fast
if getattr(sys, "frozen", False):
    _home = os.environ.get("LANTERNA_HOME") or (os.path.join(os.environ["LOCALAPPDATA"], "Lanterna")
                                                if os.environ.get("LOCALAPPDATA") else "")
    if _home:
        sys.dont_write_bytecode = False
        sys.pycache_prefix = os.path.join(_home, "cache", "pyc")

from lanterna.gui import main  # noqa: E402  (after the cache is set)

if __name__ == "__main__":
    sys.exit(main())
