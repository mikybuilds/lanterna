"""code_check: does the C/C++ code compile? For a Windhawk mod (a .wh.cpp file with a ==WindhawkMod== header) it is
built the way Windhawk builds it: its own clang, its own flags (Compiler/compile_flags.txt), the mod's
@compilerOptions and @architecture, linked against windhawk.lib, into a temporary folder that is removed after. Nothing
is run and nothing is written into the project. Other C/C++ files get a syntax check with the clang++ or g++ found on
the computer. (The user's Windhawk mod, 13.12: a model guessing the command got a false error without Windhawk's
WINVER flags.)"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

CHECK_TIMEOUT = 240
ERR_LINES = 60                       # compiler lines the model gets back
C_EXT = (".c", ".cc", ".cpp", ".cxx", ".c++", ".h", ".hh", ".hpp", ".hxx", ".ipp", ".inl")
_HEADER = re.compile(r"//\s*==WindhawkMod==(.*?)//\s*==/WindhawkMod==", re.S)
# Windhawk's @architecture names → (clang target, the Engine folder with windhawk.lib)
_ARCH = {"x86": ("i686-w64-mingw32", "32"), "x86-64": ("x86_64-w64-mingw32", "64"),
         "amd64": ("x86_64-w64-mingw32", "64"), "arm64": ("aarch64-w64-mingw32", "arm64")}
# what @compilerOptions may pass on (libraries, defines, includes, warnings, the language version): nothing that
# loads a plugin or writes a file elsewhere
_OPT_OK = re.compile(r"^(-l(?!oad$)[\w.+-]+|-D[\w]+(=\S*)?|-U\w+|-I\S+|-std=[\w+]+|-W[\w=+-]+|-f[\w=+-]+|-O[0-3sz]?|-g\d?|"
                     r"-m[\w=+-]+|-x|c\+\+|-include|[\w.]+\.h)$")


class CheckError(Exception):
    pass


def windhawk_header(text: str) -> dict | None:
    """The ==WindhawkMod== block as {"id", "version", "architecture": [...], "compilerOptions": [...] …}; None when the
    file isn't a Windhawk mod."""
    m = _HEADER.search(text[:20000])
    if not m:
        return None
    out: dict = {"architecture": [], "compilerOptions": []}
    for line in m.group(1).splitlines():
        kv = re.match(r"\s*//\s*@([\w:-]+)\s*(.*?)\s*$", line)
        if not kv:
            continue
        key, val = kv.group(1), kv.group(2)
        if key == "architecture":
            out["architecture"].append(val.lower())
        elif key == "compilerOptions":
            out["compilerOptions"] += val.split()
        elif key not in out:
            out[key] = val
    return out


def windhawk_home() -> Path | None:
    """Where Windhawk is installed (its Compiler and Engine folders), or None."""
    cands: list[Path] = []
    if sys.platform == "win32":
        try:
            import winreg
            for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
                for key in (r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Windhawk",
                            r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Windhawk"):
                    try:
                        with winreg.OpenKey(hive, key) as k:
                            cands.append(Path(winreg.QueryValueEx(k, "InstallLocation")[0]))
                    except OSError:
                        pass
        except ImportError:
            pass
        for env in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
            if os.environ.get(env):
                cands.append(Path(os.environ[env]) / "Windhawk")
        cands.append(Path.home() / "Windhawk")
    for c in cands:
        if (c / "Compiler" / "bin" / "clang++.exe").is_file():
            return c
    return None


def _engine_lib(home: Path, folder: str) -> Path | None:
    """The newest Engine/<version>/<folder> with windhawk.lib."""
    best = None
    for d in (home / "Engine").glob("*"):
        lib = d / folder / "windhawk.lib"
        if lib.is_file():
            ver = tuple(int(x) for x in re.findall(r"\d+", d.name)[:4])
            if best is None or ver > best[0]:
                best = (ver, lib.parent)
    return best[1] if best else None


def _flags(home: Path) -> list[str]:
    """Windhawk's own compile flags (what its editor uses), without the target, the editing define and -x c++."""
    f = home / "Compiler" / "compile_flags.txt"
    words = [w.strip() for w in f.read_text(encoding="utf-8", errors="replace").splitlines() if w.strip()] \
        if f.is_file() else ["-std=c++23", "-DUNICODE", "-D_UNICODE", "-DWINVER=0x0A00", "-D_WIN32_WINNT=0x0A00",
                             "-D_WIN32_IE=0x0A00", "-DNTDDI_VERSION=0x0A000008", "-D__USE_MINGW_ANSI_STDIO=0",
                             "-DWH_MOD", "-include", "windhawk_api.h"]
    out, skip = [], False
    for w in words:
        if skip:
            skip = False
            continue
        if w in ("-target", "-x"):
            skip = True
            continue
        if w == "-DWH_EDITING":
            continue
        out.append(w)
    return out


def _short(text: str, folder: Path) -> str:
    """The compiler names files by their full path (with the user's name in it): the file name is enough."""
    for f in {str(folder), str(folder).replace("\\", "/")}:
        for sep in ("\\", "/"):
            text = text.replace(f + sep, "")
    return text


def _run(argv: list[str], cwd: Path) -> tuple[int, str, float]:
    t0 = time.monotonic()
    try:
        r = subprocess.run(argv, cwd=str(cwd), capture_output=True, timeout=CHECK_TIMEOUT,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired:
        raise CheckError(f"The compiler didn't finish in {CHECK_TIMEOUT} s.") from None
    except OSError as e:
        raise CheckError(f"The compiler couldn't start: {e}") from None
    text = _short((r.stdout + r.stderr).decode("utf-8", errors="replace"), cwd)
    return r.returncode, text, time.monotonic() - t0


def _summary(text: str, name: str) -> str:
    """The compiler's messages, the errors first, short: what the model needs to fix them."""
    lines = [ln for ln in text.replace("\r\n", "\n").split("\n") if ln.strip()]
    errs = sum(1 for ln in lines if re.search(r"\berror:", ln))
    warns = sum(1 for ln in lines if re.search(r"\bwarning:", ln))
    head = f"{errs} error(s), {warns} warning(s)"
    if len(lines) > ERR_LINES:
        lines = lines[:ERR_LINES] + [f"[… {len(lines) - ERR_LINES} more lines: fix these first and check again]"]
    return head + ":\n" + "\n".join(lines) if lines else head


def check_windhawk(path: Path, text: str, head: dict, home: Path) -> tuple[bool, str, str]:
    """Builds the mod as Windhawk does, for each of its architectures. (ok, report, the command shown to the user)."""
    archs = [a for a in head["architecture"] if a in _ARCH] or ["x86-64", "x86"]
    if sys.platform == "win32" and "arm64" not in archs and os.environ.get("PROCESSOR_ARCHITECTURE", "").upper() == "ARM64":
        archs.append("arm64")
    allowed = lambda o: bool(_OPT_OK.match(o)) and "plugin" not in o.lower()   # noqa: E731  (no compiler plugins)
    opts = [o for o in head["compilerOptions"] if allowed(o)]
    dropped = [o for o in head["compilerOptions"] if not allowed(o)]
    clang = home / "Compiler" / "bin" / "clang++.exe"
    mod_id = re.sub(r"[^\w.-]", "", head.get("id") or path.name.split(".")[0]) or "mod"
    version = re.sub(r"[^\w.-]", "", head.get("version") or "1.0") or "1.0"
    reports, ok, seen = [], True, {}
    tmp = Path(tempfile.mkdtemp(prefix="lanterna-wh-"))
    try:
        for arch in dict.fromkeys(archs):
            target, folder = _ARCH[arch]
            lib = _engine_lib(home, folder)
            argv = [str(clang), *_flags(home), "-target", target, "-O2", "-shared", f'-DWH_MOD_ID=L"{mod_id}"',
                    f'-DWH_MOD_VERSION=L"{version}"', str(path), "-o", str(tmp / f"{mod_id}_{folder}.dll")]
            if lib:
                argv += [f"-L{lib}", "-lwindhawk"]
            else:
                argv[argv.index("-shared")] = "-fsyntax-only"      # no windhawk.lib for this architecture: compile only
                argv = argv[:argv.index("-o")]
            argv += opts
            code, out, took = _run(argv, path.parent)
            out = _short(out, tmp)
            good = code == 0
            ok = ok and good
            what = "builds" if lib else "compiles (not linked: no windhawk.lib for it)"
            if out.strip() and out in seen:                     # the same messages as another architecture
                reports.append(f"{arch}: {'builds' if good else 'FAILED'} with the same messages as {seen[out]}")
                continue
            seen[out] = arch
            reports.append(f"{arch}: " + (f"{what} without errors in {took:.0f} s" + (
                f"; {_summary(out, path.name)}" if out.strip() else "") if good else
                f"FAILED in {took:.0f} s, {_summary(out, path.name)}"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    note = (f"\n(Not passed on from @compilerOptions: {' '.join(dropped)})" if dropped else "")
    shown = f"Windhawk clang++ {path.name} ({', '.join(dict.fromkeys(archs))})"
    return ok, f"Windhawk mod {head.get('id') or path.name} {head.get('version') or ''}".strip() + ", built with " \
        f"Windhawk's own compiler and flags (as Windhawk does when you compile it):\n" + "\n".join(reports) + note, shown


def find_compilers() -> list[str]:
    """clang++ and g++ on this computer, in the order they are tried."""
    out = [w for n in ("clang++", "g++") if (w := shutil.which(n))]
    for c in (Path("C:/mingw64/bin/g++.exe"), Path("C:/msys64/ucrt64/bin/g++.exe"), Path("C:/msys64/mingw64/bin/g++.exe"),
              Path("C:/Program Files/LLVM/bin/clang++.exe")):
        if c.is_file():
            out.append(str(c))
    return list(dict.fromkeys(out))


def find_compiler() -> str:
    """The first clang++ or g++ on this computer ("" = none)."""
    return next(iter(find_compilers()), "")


_PROBE = "#include <vector>\n#include <string>\nint main() { std::vector<std::string> v{\"a\"}; return (int)v.size(); }\n"
_WORKS: dict[str, str] = {}             # compiler → "" (it works) or its first error, once a run


def _probe(exe: str) -> str:
    """"" when this compiler builds a small standard program here; else its first error. A compiler without its
    standard library (a bare LLVM, a Visual Studio too new for it) fails on every file: its errors say nothing about
    the project's code (Windows CI, 13.12)."""
    if exe not in _WORKS:
        with tempfile.TemporaryDirectory(prefix="lanterna-probe-") as d:
            f = Path(d) / "probe.cpp"
            f.write_text(_PROBE, encoding="utf-8")
            code, out, _ = _run([exe, "-fsyntax-only", "-std=c++20", str(f)], Path(d))
            first = next((ln.strip() for ln in out.splitlines() if "error" in ln.lower()), out.strip()[:200])
            _WORKS[exe] = "" if code == 0 else (_short(first, Path(d))[:240] or "it failed")
    return _WORKS[exe]


def working_compiler() -> tuple[str, list[str]]:
    """The first compiler that works here, and the errors of those that don't."""
    bad = []
    for exe in find_compilers():
        err = _probe(exe)
        if not err:
            return exe, bad
        bad.append(f"{Path(exe).stem}: {err}")
    return "", bad


def check_plain(path: Path, root: Path) -> tuple[bool, str, str]:
    """A syntax check of one C/C++ file with the compiler found here, the project's include folders on the path."""
    exe, bad = working_compiler()
    if not exe and bad:
        raise CheckError("The C++ compiler on this computer can't build even a small standard program (its standard "
                         "library is missing or doesn't fit it), so it can't say anything about this project's code: "
                         + "; ".join(bad) + ". The user can install a complete one (for example: winget install "
                         "BrechtSanders.WinLibs.POSIX.UCRT), or the project may have its own build (CMake, a "
                         "Makefile, Visual Studio): run that with code_run.")
    if not exe:
        raise CheckError("No C++ compiler (clang++ or g++) was found on this computer. The user can install one "
                         "(for example: winget install BrechtSanders.WinLibs.POSIX.UCRT), or the project may have its "
                         "own build (CMake, a Makefile, Visual Studio): run that with code_run.")
    cpp = path.suffix.lower() not in (".c",)
    incs = [f"-I{d}" for d in (root, root / "include", root / "src", path.parent) if d.is_dir()]
    argv = [exe, "-fsyntax-only", *(["-std=c++20"] if cpp else []), *dict.fromkeys(incs), str(path)]
    code, out, took = _run(argv, root)
    name = Path(exe).stem
    report = (f"{path.name}: compiles without errors with {name} in {took:.0f} s (a syntax and type check of this "
              "file only, not a link of the whole program)" if code == 0 else f"{path.name}: FAILED with {name}")
    if out.strip():
        report += "; " + _summary(out, path.name)
    return code == 0, report, f"{name} -fsyntax-only {path.name}"
