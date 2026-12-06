# Builds dist\Lanterna\Lanterna.exe (folder build, fast start). Run from the repo root:
#   powershell -ExecutionPolicy Bypass -File packaging\build_windows.ps1
$ErrorActionPreference = "Stop"
$py = if (Test-Path ".venv\Scripts\python.exe") { ".venv\Scripts\python.exe" } else { "python" }
& $py -m pip install --quiet ".[gui]" pyinstaller pillow
& $py packaging\make_icon.py
# the same files give the same build (Python's hash seed, the dates PyInstaller writes): an update by files then
# takes only what really changed, not Lanterna.exe and the standard library every time
$env:PYTHONHASHSEED = "1"
$env:SOURCE_DATE_EPOCH = "1577836800"
& $py -m PyInstaller --noconfirm --clean --windowed --name Lanterna `
    --icon packaging\lanterna.ico `
    --add-data "src\lanterna\ui;lanterna\ui" `
    --add-data "src\lanterna\locale;lanterna\locale" `
    --add-data "src\lanterna\chrome;lanterna\chrome" `
    --add-data "src\lanterna\phone_app;lanterna\phone_app" `
    --collect-submodules keyring `
    --collect-all webview `
    --collect-all pypdfium2 `
    --collect-all pypdfium2_raw `
    --additional-hooks-dir packaging\hooks `
    packaging\lanterna_gui.py
Write-Host "Built: dist\Lanterna\Lanterna.exe"

# the list of the program's files (Lanterna's update by files) and the portable zip; before Setup.exe, which carries the list
$version = & $py -c "import lanterna; print(lanterna.__version__)"
& $py tools\update_pack.py dist\Lanterna $version
if ($LASTEXITCODE -ne 0) { throw "update_pack failed" }

# Setup.exe when Inno Setup 6 is installed (the release workflow on GitHub always builds it)
$iscc = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"
if (Test-Path $iscc) {
    $homepage = & $py -c "import lanterna; print(lanterna.HOMEPAGE)"
    & $iscc "/DAppVersion=$version" "/DHomepage=$homepage" packaging\lanterna.iss
    Write-Host "Built: dist\Lanterna-Setup-$version.exe"
} else {
    Write-Host "Inno Setup 6 not found: skipped Setup.exe"
}
