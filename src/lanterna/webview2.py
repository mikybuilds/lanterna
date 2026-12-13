"""Microsoft Edge WebView2, the engine Lanterna's window draws its page with on Windows.

Windows 11 and most of Windows 10 have it. Windows 10 LTSC (Enterprise/IoT, 1809 and 2019/2021), Windows Server and
some untouched older installs come without it; pywebview then quietly falls back to Internet Explorer's engine
(MSHTML), which can't run the page, and the window stays empty with only the lantern (a user's report, 13.12). So
before the window opens Lanterna looks for it and, when it is missing, says so and offers Microsoft's own installer.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

# Microsoft's Evergreen bootstrapper (about 2 MB; it downloads the rest itself) and the page about it
BOOTSTRAPPER = "https://go.microsoft.com/fwlink/p/?LinkId=2124703"
PAGE = "https://developer.microsoft.com/microsoft-edge/webview2/"
MIN_VERSION = (86, 0, 622, 0)          # the oldest one pywebview uses
INSTALL_TIMEOUT = 15 * 60
# the runtime and its beta, dev and canary channels (Microsoft's EdgeUpdate client ids)
_CLIENTS = ("{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}", "{2CD8A007-E189-409D-A2C8-9AF4EF3C72AA}",
            "{0D50BFEC-CD6A-4F9A-964C-C7416E3ACB10}", "{65C35B14-6C1D-4122-AC46-7148CC9D6497}")


def _parse(v: str) -> tuple[int, ...]:
    try:
        return tuple(int(x) for x in str(v).split("."))
    except ValueError:
        return ()


def version() -> str:
    """The newest WebView2 on this computer ("" = none, or one too old), as pywebview looks for it."""
    if sys.platform != "win32":
        return ""
    import winreg
    best = ""
    for client in _CLIENTS:
        for hive, sub in ((winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients"),
                          (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\EdgeUpdate\Clients"),
                          (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\EdgeUpdate\Clients")):
            try:
                with winreg.OpenKey(hive, rf"{sub}\{client}") as k:
                    pv = str(winreg.QueryValueEx(k, "pv")[0])
            except OSError:
                continue
            if _parse(pv) >= MIN_VERSION and _parse(pv) > _parse(best):
                best = pv
    return best


def _box(text: str, title: str, flags: int) -> int:
    import ctypes
    return ctypes.windll.user32.MessageBoxW(None, text, title, flags)


def _signed_by_microsoft(path: Path) -> bool:
    """Windows itself checks the file's signature: valid, and signed by Microsoft. Windows PowerShell 5.1 by its full
    path and with its own module path: started from PowerShell 7, it would inherit 7's PSModulePath and fail to load
    Get-AuthenticodeSignature (GitHub's Windows machines, 13.12)."""
    import os
    root = os.environ.get("SystemRoot") or r"C:\Windows"
    exe = Path(root) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    ps = ("Import-Module Microsoft.PowerShell.Security; "
          "$s = Get-AuthenticodeSignature -LiteralPath $env:LANTERNA_SIGNED_FILE; "
          "if ($s.Status -eq 'Valid' -and $s.SignerCertificate.Subject -match 'O=Microsoft Corporation') { 'ok' } "
          "else { 'no: ' + $s.Status + ' ' + $s.SignerCertificate.Subject }")
    env = {k: v for k, v in os.environ.items() if k.upper() != "PSMODULEPATH"}
    env["LANTERNA_SIGNED_FILE"] = str(path)     # the path goes in the environment, never into the command's text
    try:
        r = subprocess.run([str(exe) if exe.is_file() else "powershell", "-NoProfile", "-NonInteractive",
                            "-ExecutionPolicy", "Bypass", "-Command", ps], capture_output=True, text=True,
                           timeout=60, creationflags=0x08000000, env=env)
    except (OSError, subprocess.SubprocessError) as e:
        _why.append(str(e))
        return False
    if r.stdout.strip() != "ok":
        _why.append((r.stdout.strip() + " " + r.stderr.strip())[:400])
    return r.stdout.strip() == "ok"


_why: list[str] = []                    # why the last checks said no (the error log and tests show it)


def install() -> str:
    """Downloads Microsoft's installer, checks its signature and runs it (its own window shows the progress).
    "" = installed; otherwise why not."""
    import httpx
    with tempfile.TemporaryDirectory(prefix="lanterna-webview2-") as d:
        exe = Path(d) / "MicrosoftEdgeWebview2Setup.exe"
        try:
            with httpx.stream("GET", BOOTSTRAPPER, follow_redirects=True, timeout=60) as r:
                r.raise_for_status()
                with exe.open("wb") as f:
                    for chunk in r.iter_bytes():
                        f.write(chunk)
                        if f.tell() > 50 * 1024 * 1024:
                            return "the download was far bigger than Microsoft's installer"
        except httpx.HTTPError:
            return "it couldn't be downloaded (no internet?)"
        if not _signed_by_microsoft(exe):
            try:
                from . import errlog
                errlog.error("webview2 signature", RuntimeError(_why[-1] if _why else "?"))
            except Exception:                               # noqa: BLE001
                pass
            return "the downloaded file isn't signed by Microsoft"
        try:
            subprocess.run([str(exe), "/install"], timeout=INSTALL_TIMEOUT)
        except (OSError, subprocess.SubprocessError):
            return "Microsoft's installer didn't finish"
    return "" if version() else "Microsoft's installer ended without installing it"


def ensure(lang: str = "en") -> bool:
    """True when the window can open (WebView2 is here, or was just installed); False after telling the user."""
    if sys.platform != "win32" or version():
        return True
    from .i18n import t
    title = "Lanterna"
    ask = t("Lanterna's window needs Microsoft Edge WebView2, a free part of Windows from Microsoft. This computer "
            "doesn't have it (Windows 10 LTSC and some older versions come without it), so the window would stay "
            "empty.\n\nInstall it now? Lanterna downloads Microsoft's own installer from microsoft.com, checks that "
            "Microsoft signed it and starts it. It takes a few minutes (about 150 MB).", lang)
    if _box(ask, title, 0x4 | 0x20) != 6:                  # Yes/No, a question; 6 = Yes
        _open_page()
        return False
    why = install()
    if not why:
        return True
    _box(t("WebView2 wasn't installed: {why}. Lanterna opens Microsoft's page about it: download the «Evergreen "
           "Bootstrapper» there, run it, then start Lanterna again.", lang, why=t(why, lang)), title, 0x30)
    _open_page()
    return False


def _open_page() -> None:
    import webbrowser
    try:
        webbrowser.open(PAGE)
    except Exception:                                       # noqa: BLE001  the message already says where
        pass
