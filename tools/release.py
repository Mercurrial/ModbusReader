# tools/release.py
"""Prepare a release: pick the version, write it everywhere it appears.

    python tools/release.py            # the next calendar version for today
    python tools/release.py 26.11.0    # an explicit one
    python tools/release.py --show     # current and next, change nothing

Versions are CALENDAR versions, YY.MM.N: 26.10.0 is the first release of
October 2026, 26.10.1 the next one that month, 26.11.0 the first in November.
The number says how fresh a copy is; it only ever grows (26.x > the 2.x of
the semantic-version era), which is all the updater compares.

Writes app/version.py (APP_VERSION, RELEASE_DATE) and the CHANGELOG: the
upcoming section "## [Не выпущено]" becomes "## [26.10.1] — 2026-10-21"
(re-running for the same version refreshes the date), a link reference
"[26.10.1]: …/releases/tag/v26.10.1" is added under "[Не выпущено]", which
then compares against the new tag. A README «Версия **X**» line, if
present, is kept in step. The project site needs nothing: it reads the
version from app/version.py when it is built (tools/mkdocs_hooks.py).

Publishing: every version gets its own tag vYY.MM.N, which stays in the
history — but there is only ONE GitHub release. A new version replaces that
release's files and moves it to the new tag, so the installer is always the
same single download (releases/latest/download/ModbusReader-Setup.exe). This
script does not commit, tag or publish — it prints those steps.
"""
import datetime
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

REPO_URL = "https://github.com/Mercurrial/ModbusReader"
UNRELEASED = "Не выпущено"
# All built by CI for the tag (.github/workflows/build.yml) — the Windows
# files signed there when SignPath is configured — and downloaded with
# "gh run download <run> -D dist/ci -n windows -n linux -n macos":
ASSETS = ("dist/ci/windows/ModbusReader-Setup.exe",
          "dist/ci/windows/ModbusReader.exe",
          "dist/ci/windows/ModbusReader_debug.exe",
          "dist/ci/linux/dist/ModbusReader-x86_64.AppImage",
          "dist/ci/macos/dist/ModbusReader-macOS-arm64.zip")
_VERSION_RE = re.compile(r"^\d{2}\.(?:[1-9]|1[0-2])\.\d+$")


def parse(v: str) -> tuple:
    return tuple(int(x) for x in v.split("."))


def next_version(current: str, today: datetime.date) -> str:
    """The first release of a month is YY.MM.0; each further one in the same
    month adds one to the last number."""
    yy, mm = today.year % 100, today.month
    cur = parse(current) if re.fullmatch(r"\d+\.\d+\.\d+", current) else (0, 0, 0)
    if cur[:2] == (yy, mm):
        return f"{yy}.{mm}.{cur[2] + 1}"
    return f"{yy}.{mm}.0"


def _sub_once(pattern: str, repl: str, text: str, what: str) -> str:
    new, n = re.subn(pattern, repl, text, count=1, flags=re.M)
    if n != 1:
        sys.exit(f"release: could not find {what}")
    return new


def _write(path: str, text: str):
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                         dir=os.path.dirname(path), delete=False) as f:
            tmp = f.name
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        if tmp is not None and os.path.exists(tmp):
            os.unlink(tmp)
        raise


def apply(version: str, date: str, root: str = ROOT):
    version_path = os.path.join(root, "app", "version.py")
    with open(version_path, encoding="utf-8") as f:
        version_text = f.read()
    version_text = _sub_once(r'^APP_VERSION = ".*"$', f'APP_VERSION = "{version}"',
                             version_text, "APP_VERSION")
    version_text = _sub_once(r'^RELEASE_DATE = ".*"$', f'RELEASE_DATE = "{date}"',
                             version_text, "RELEASE_DATE")

    changelog_path = os.path.join(root, "CHANGELOG.md")
    with open(changelog_path, encoding="utf-8") as f:
        s = f.read()
    head = re.compile(r"^## \[(?:" + re.escape(UNRELEASED) + "|" + re.escape(version)
                      + r")\](?: — \d{4}-\d{2}-\d{2})?[ \t]*$", re.M)
    if not head.search(s):
        sys.exit(f"release: CHANGELOG has no «## [{UNRELEASED}]» section to release")
    s = head.sub(f"## [{version}] — {date}", s, count=1)
    # A "Готовится к выпуску как X." note under the heading is done with.
    s = re.sub(r"^(## \[" + re.escape(version) + r"\][^\n]*\n)\nГотовится к выпуску[^\n]*\n",
               r"\1", s, count=1, flags=re.M)
    link = f"[{version}]: {REPO_URL}/releases/tag/v{version}"
    if link not in s:
        # Newest version first: right above the earlier versions' links
        # (below "[Не выпущено]", which stays on top).
        refs = re.search(r"^\[(?!" + re.escape(UNRELEASED) + r"\])[^\]]+\]: ", s, re.M)
        if refs:
            s = s[:refs.start()] + link + "\n" + s[refs.start():]
        else:
            s = s.rstrip("\n") + "\n\n" + link + "\n"
    # "[Не выпущено]" compares against the newest tag from now on.
    s = re.sub(r"^\[" + re.escape(UNRELEASED) + r"\]: .*$",
               f"[{UNRELEASED}]: {REPO_URL}/compare/v{version}...HEAD", s, flags=re.M)

    # The README shows the version through a release badge; an explicit
    # «Версия **X**» line, if one is ever added back, is kept in step.
    readme_path = os.path.join(root, "README.md")
    with open(readme_path, encoding="utf-8") as f:
        readme = f.read()
    new_readme = re.sub(r"Версия \*\*[^*]+\*\*", f"Версия **{version}**", readme, count=1)

    # Prepare all changes before writing. If a write fails, a retry can
    # reuse the release heading and still select the same version.
    _write(changelog_path, s)
    if new_readme != readme:
        _write(readme_path, new_readme)
    _write(version_path, version_text)


def main():
    from app.version import APP_VERSION
    today = datetime.date.today()
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    version = args[0] if args else next_version(APP_VERSION, today)
    if "--show" in sys.argv:
        print(f"current {APP_VERSION}, next {next_version(APP_VERSION, today)}")
        return
    if not _VERSION_RE.match(version):
        sys.exit(f"release: {version!r} is not YY.MM.N")
    if _VERSION_RE.match(APP_VERSION) and parse(version) < parse(APP_VERSION):
        sys.exit(f"release: {version} is older than {APP_VERSION}")
    apply(version, today.isoformat())
    print(f"ModbusReader {version} ({today.isoformat()}) written to app/version.py "
          "and CHANGELOG.md. Next:")
    print("  python -m pytest")
    print(f'  git commit -m "release: {version}" -- app/version.py CHANGELOG.md README.md')
    print(f'  git tag -a v{version} -m "ModbusReader {version}"')
    print(f"  git push origin main v{version}")
    print("  The tag starts the build workflow in Actions. If SignPath is configured, approve both requests.")
    print("  gh run download <build run of the tag> -D dist/ci -n windows -n linux -n macos")
    # ONE release: replace its files, THEN move it to the new tag. In that
    # order a copy never sees the new number next to the old build (it would
    # install the old one and be offered the update again). The old tag stays.
    print("The repository keeps ONE release; <cur> = the tag it carries now:")
    print("  gh release upload <cur> --clobber " + " ".join(ASSETS))
    print(f'  gh release edit <cur> --tag v{version} --title "ModbusReader {version}" '
          "--notes-file <notes>")


if __name__ == "__main__":
    main()
