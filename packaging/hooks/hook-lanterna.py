# PyInstaller hook for Lanterna's own code (packaging/build_windows.ps1 passes --additional-hooks-dir packaging\hooks).
# Its modules go next to the program as plain .py files (_internal/lanterna/*.py), not into the archive inside
# Lanterna.exe: an update by files (updates.py, 1.1.11b17) then replaces only the few files a version changed, and
# Lanterna.exe (the libraries) stays the same between versions. packaging/lanterna_gui.py keeps their compiled form
# in Lanterna's data folder, so starting stays fast.
module_collection_mode = "py"
