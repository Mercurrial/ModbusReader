"""Self-update: the feed, the download, the hand-over, the one question.

Nothing here goes online: urlopen is replaced by fakes. The hand-over is
exercised for real — a stand-in "old app" process holds the target file, the
swap must wait for it and then put the new bytes in place.
"""
import hashlib
import io
import json
import os
import subprocess
import sys
import time
import urllib.error

import pytest
from PyQt6.QtWidgets import QApplication

from app import settings_manager
from core import updater
from app.version import APP_VERSION

EXE_BYTES = b"MZ" + b"\x90" * 5000


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _release_json(ver="99.1.0", **over):
    data = {
        "tag_name": f"v{ver}", "draft": False, "prerelease": False,
        "html_url": f"https://github.com/o/r/releases/tag/v{ver}",
        "body": "## Новое\n- **Чтение блоками**\n- [ссылка](https://x)\n",
        "assets": [
            {"name": "ModbusReader.exe", "size": len(EXE_BYTES),
             "digest": "sha256:" + _sha(EXE_BYTES),
             "browser_download_url": f"https://github.com/o/r/releases/download/v{ver}/ModbusReader.exe"},
            {"name": "ModbusReader_debug.exe", "size": 10, "digest": "sha256:" + "a" * 64,
             "browser_download_url": f"https://github.com/o/r/releases/download/v{ver}/ModbusReader_debug.exe"},
            {"name": "ModbusReader-Setup.exe", "size": 20, "digest": "sha256:" + "b" * 64,
             "browser_download_url": f"https://github.com/o/r/releases/download/v{ver}/ModbusReader-Setup.exe"},
        ],
    }
    data.update(over)
    return data


class _Resp(io.BytesIO):
    def __init__(self, data: bytes, url="https://objects.githubusercontent.com/x"):
        super().__init__(data)
        self._url = url
        self.headers = {"Content-Length": str(len(data))}

    def geturl(self):
        return self._url

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


# ── versions / feed ────────────────────────────────────────────────
def test_versions_compare_as_numbers():
    assert updater.parse_version("v2.10.0") == (2, 10, 0)
    assert updater.parse_version("2.3") == (2, 3, 0)
    assert updater.parse_version("ModbusReader-Setup-2.4.1.exe") == (2, 4, 1)
    assert updater.parse_version("is-7_1_0") == (7, 1, 0)
    assert updater.parse_version("latest") is None
    assert updater.is_newer("2.10.0", "2.9.9")
    assert not updater.is_newer("2.3.0", "2.3.0")
    assert not updater.is_newer("garbage", "2.3.0")


@pytest.mark.parametrize("kind,exe,want", [
    ("portable", "ModbusReader.exe", "ModbusReader.exe"),
    ("portable", "ModbusReader_debug.exe", "ModbusReader_debug.exe"),
    ("portable", "ModbusReader (1).exe", "ModbusReader.exe"),
    ("installed", "ModbusReader.exe", "ModbusReader-Setup.exe"),
])
def test_each_kind_of_copy_gets_its_own_build(kind, exe, want):
    rel = updater.parse_release(_release_json(), kind, exe)
    assert rel.version == "99.1.0" and rel.asset_name == want
    assert len(rel.sha256) == 64


def test_the_installer_keeps_its_name_but_a_download_is_versioned():
    """One permanent link: every release carries ModbusReader-Setup.exe.
    The local copy still gets the version in its name — that is what lets
    cleanup_downloads() tell an old download from a pending one."""
    rel = updater.parse_release(_release_json("99.1.0"), "installed", "ModbusReader.exe")
    assert rel.asset_name == "ModbusReader-Setup.exe"
    assert updater._download_name(rel) == "ModbusReader-Setup-99.1.0.exe"
    old = updater.parse_release(_release_json("99.1.0", assets=[
        {"name": "ModbusReader-Setup-99.1.0.exe", "size": 20, "digest": "sha256:" + "b" * 64,
         "browser_download_url": "https://github.com/o/r/releases/download/v99.1.0/x.exe"}]),
        "installed", "ModbusReader.exe")
    assert old.asset_name == "ModbusReader-Setup-99.1.0.exe"     # the old style still works


def test_release_notes_are_plain_text():
    rel = updater.parse_release(_release_json(), "portable")
    assert rel.notes == "Новое\n• Чтение блоками\n• ссылка"


@pytest.mark.parametrize("name,tag,want", [
    ("ModbusReader 26.10.1", "v26.10.1", "26.10.1"),  # the usual: both agree
    ("ModbusReader 26.10.2", "v26.10.1", "26.10.2"),  # renamed before re-tagged
    ("26.10.1", "latest", "26.10.1"),                 # a tag without a number
    ("", "v2.2.0", "2.2.0"),                          # no title: the tag
])
def test_the_version_comes_from_the_release_title(name, tag, want):
    """The one release is moved from tag to tag; its title is what a person
    reads on the page, so it is read first and the tag is the fallback."""
    rel = updater.parse_release(_release_json(name=name, tag_name=tag), "portable")
    assert rel is not None and rel.version == want


def test_a_release_without_any_version_is_ignored():
    assert updater.parse_release(_release_json(name="Downloads", tag_name="latest"),
                                 "portable") is None


def test_drafts_and_prereleases_are_not_offered():
    assert updater.parse_release(_release_json(draft=True), "portable") is None
    assert updater.parse_release(_release_json(prerelease=True), "portable") is None


def test_release_without_a_matching_build_still_points_to_its_page():
    data = _release_json(assets=[])
    rel = updater.parse_release(data, "installed")
    assert rel.asset_url == "" and rel.page_url.endswith("v99.1.0")


def test_fetch_offers_only_a_newer_version(monkeypatch):
    seen = {}

    def fake(req, timeout):
        seen["url"] = req.full_url
        return _Resp(json.dumps(_release_json(APP_VERSION)).encode())
    monkeypatch.setattr(updater.urllib.request, "urlopen", fake)
    assert updater.fetch_latest("o/r", "portable", "ModbusReader.exe") is None
    assert seen["url"] == "https://api.github.com/repos/o/r/releases/latest"
    monkeypatch.setattr(updater.urllib.request, "urlopen",
                        lambda req, timeout: _Resp(json.dumps(_release_json()).encode()))
    assert updater.fetch_latest("o/r", "portable", "ModbusReader.exe").version == "99.1.0"


@pytest.mark.parametrize("exc,code", [
    (urllib.error.HTTPError("u", 404, "nf", {}, None), "not_found"),
    (urllib.error.HTTPError("u", 403, "rl", {}, None), "rate_limit"),
    (urllib.error.HTTPError("u", 500, "x", {}, None), "http"),
    (urllib.error.URLError("no route"), "offline"),
    (TimeoutError("slow"), "offline"),
])
def test_fetch_failures_say_why(monkeypatch, exc, code):
    def boom(req, timeout):
        raise exc
    monkeypatch.setattr(updater.urllib.request, "urlopen", boom)
    with pytest.raises(updater.UpdateError) as e:
        updater.fetch_latest("o/r", "portable")
    assert e.value.code == code


def test_garbage_reply_is_a_readable_error(monkeypatch):
    monkeypatch.setattr(updater.urllib.request, "urlopen",
                        lambda req, timeout: _Resp(b"<html>"))
    with pytest.raises(updater.UpdateError) as e:
        updater.fetch_latest("o/r", "portable")
    assert e.value.code == "bad_reply"


# ── download ───────────────────────────────────────────────────────
def _rel(**over):
    rel = updater.parse_release(_release_json(), "portable", "ModbusReader.exe")
    for k, v in over.items():
        setattr(rel, k, v)
    return rel


def test_download_verifies_and_reports_progress(tmp_path, monkeypatch):
    monkeypatch.setattr(updater.urllib.request, "urlopen",
                        lambda req, timeout: _Resp(EXE_BYTES))
    steps = []
    path = updater.download(_rel(), str(tmp_path), progress=lambda d, t: steps.append((d, t)))
    assert open(path, "rb").read() == EXE_BYTES
    assert os.path.basename(path) == "ModbusReader-99.1.0.exe"
    assert steps[-1] == (len(EXE_BYTES), len(EXE_BYTES))
    assert not [n for n in os.listdir(tmp_path) if n.endswith(".part")]


def test_a_verified_earlier_download_is_reused(tmp_path, monkeypatch):
    (tmp_path / "ModbusReader-99.1.0.exe").write_bytes(EXE_BYTES)

    def never(req, timeout):
        raise AssertionError("downloaded again")
    monkeypatch.setattr(updater.urllib.request, "urlopen", never)
    assert updater.download(_rel(), str(tmp_path)).endswith("ModbusReader-99.1.0.exe")


@pytest.mark.parametrize("body,over,code", [
    (b"MZ" + b"\x00" * 5000, {}, "checksum"),              # wrong bytes
    (EXE_BYTES[:100], {}, "size"),                          # cut short
    (b"PK" + b"\x90" * 5000, {"sha256": _sha(b"PK" + b"\x90" * 5000)}, "bad_reply"),
    (EXE_BYTES, {"sha256": ""}, "checksum"),                # no digest → no install
    (EXE_BYTES, {"asset_url": "http://evil/x.exe"}, "no_build"),
])
def test_a_bad_download_is_refused_and_removed(tmp_path, monkeypatch, body, over, code):
    monkeypatch.setattr(updater.urllib.request, "urlopen", lambda req, timeout: _Resp(body))
    with pytest.raises(updater.UpdateError) as e:
        updater.download(_rel(**over), str(tmp_path))
    assert e.value.code == code
    assert os.listdir(tmp_path) == []


def test_download_off_https_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(updater.urllib.request, "urlopen",
                        lambda req, timeout: _Resp(EXE_BYTES, url="http://mirror/x"))
    with pytest.raises(updater.UpdateError):
        updater.download(_rel(), str(tmp_path))
    assert os.listdir(tmp_path) == []


def test_download_can_be_cancelled(tmp_path, monkeypatch):
    monkeypatch.setattr(updater.urllib.request, "urlopen", lambda req, timeout: _Resp(EXE_BYTES))
    with pytest.raises(updater.UpdateError) as e:
        updater.download(_rel(), str(tmp_path), cancelled=lambda: True)
    assert e.value.code == "cancelled" and os.listdir(tmp_path) == []


def test_old_downloads_are_cleaned_up(tmp_path):
    for n in ("ModbusReader-1.0.0.exe", f"ModbusReader-Setup-{APP_VERSION}.exe",
              "ModbusReader-99.0.0.exe", "ModbusReader-99.0.0.exe.part"):
        (tmp_path / n).write_bytes(b"x")
    updater.cleanup_downloads(str(tmp_path))
    assert os.listdir(tmp_path) == ["ModbusReader-99.0.0.exe"]


# ── hand-over ──────────────────────────────────────────────────────
def test_handover_arguments():
    a = updater.handover_args("portable", r"C:\u\new.exe", r"D:\Мои\ModbusReader.exe", [11, 22])
    assert a == [r"C:\u\new.exe", "--finish-update", "--wait", "11,22",
                 "--target", r"D:\Мои\ModbusReader.exe"]
    assert updater._parse_finish_args(a) == ([11, 22], r"D:\Мои\ModbusReader.exe")
    b = updater.handover_args("installed", r"C:\u\setup.exe", "x", [33])
    assert b[0] == r"C:\u\setup.exe" and "/SILENT" in b and "/WAITPID=33" in b


def test_child_env_drops_this_bundle(monkeypatch):
    monkeypatch.setattr(sys, "_MEIPASS", r"C:\Temp\_MEI1234", raising=False)
    monkeypatch.setenv("QT_PLUGIN_PATH", r"C:\Temp\_MEI1234\PyQt6\plugins")
    env = updater.child_env()
    assert "QT_PLUGIN_PATH" not in env and env["PYINSTALLER_RESET_ENVIRONMENT"] == "1"


def _holder(path: str, hold_s: float) -> subprocess.Popen:
    """A stand-in for the old app: keeps *path* open, then exits."""
    p = subprocess.Popen([sys.executable, "-c",
                          "import sys, time; f = open(sys.argv[1], 'rb'); "
                          "time.sleep(float(sys.argv[2])); f.close()", path, str(hold_s)])
    time.sleep(0.3)
    return p


def test_finish_update_waits_for_the_old_copy_then_takes_its_place(tmp_path):
    folder = tmp_path / "Рабочий стол's"
    folder.mkdir()
    dst, new = folder / "ModbusReader.exe", tmp_path / "ModbusReader-99.1.0.exe"
    dst.write_bytes(b"OLD")
    new.write_bytes(b"NEW")
    old = _holder(str(dst), 1.5)
    args = updater.handover_args("portable", str(new), str(dst), [old.pid])
    t0 = time.monotonic()
    rc = updater.finish_update(args, source=str(new), relaunch=False)
    assert rc == 0 and dst.read_bytes() == b"NEW"
    assert time.monotonic() - t0 >= 1.0             # it did wait
    assert old.poll() is not None
    assert not (folder / "ModbusReader.exe.new").exists()


def test_finish_update_retries_while_the_file_is_still_held(tmp_path):
    """The one-file bootloader keeps the exe open a moment after the app
    process is gone — the rename is retried, not given up."""
    dst, new = tmp_path / "ModbusReader.exe", tmp_path / "n.exe"
    dst.write_bytes(b"OLD")
    new.write_bytes(b"NEW")
    holder = _holder(str(dst), 1.5)                  # NOT in the wait list
    rc = updater.finish_update(["--wait", "", "--target", str(dst)],
                               source=str(new), relaunch=False)
    holder.wait(10)
    assert rc == 0 and dst.read_bytes() == b"NEW"


@pytest.mark.skipif(os.name != "nt", reason="only Windows refuses to replace a file "
                    "another process has open; there is nothing to give up on elsewhere")
def test_finish_update_gives_up_cleanly(tmp_path):
    dst, new = tmp_path / "ModbusReader.exe", tmp_path / "n.exe"
    dst.write_bytes(b"OLD")
    new.write_bytes(b"NEW")
    holder = _holder(str(dst), 3)
    rc = updater.finish_update(["--target", str(dst)], source=str(new),
                               relaunch=False, retries=2)
    holder.wait(10)
    assert rc == 1 and dst.read_bytes() == b"OLD"
    assert not (tmp_path / "ModbusReader.exe.new").exists()
    assert updater.finish_update(["--target", str(new)], source=str(new),
                                 relaunch=False) == 2   # never onto itself


# ── where an installed copy keeps its files ────────────────────────
def test_installed_copy_keeps_settings_in_appdata(tmp_path, monkeypatch):
    app = tmp_path / "Programs" / "ModbusReader"
    app.mkdir(parents=True)
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setenv("APPDATA", str(tmp_path / "Roaming"))
    monkeypatch.setattr(settings_manager, "_APP_DIR", str(app))
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    assert settings_manager._settings_dir() == str(app)             # portable
    (app / "unins000.exe").write_bytes(b"MZ")
    assert settings_manager.is_installed_dir(str(app))
    assert settings_manager._settings_dir() == str(tmp_path / "Roaming" / "ModbusReader")
    monkeypatch.setattr(sys, "executable", str(app / "ModbusReader.exe"))
    assert updater.install_kind() == "installed"


@pytest.mark.parametrize("platform,sub", [
    ("linux", (".config", "ModbusReader")),
    ("darwin", ("Library", "Application Support", "ModbusReader")),
])
def test_linux_and_macos_builds_keep_settings_in_the_users_folder(
        tmp_path, monkeypatch, platform, sub):
    """Never beside the program there: an AppImage is read-only and a file
    written into an .app bundle breaks its signature and is lost on update —
    even when the folder happens to be writable. And never the Windows exe
    as an update: the release page is opened instead."""
    app = tmp_path / "ModbusReader.app" / "Contents" / "MacOS"
    app.mkdir(parents=True)
    monkeypatch.setattr(sys, "platform", platform)
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    monkeypatch.setattr(os.path, "expanduser", lambda p: p.replace("~", str(tmp_path / "home")))
    monkeypatch.setattr(settings_manager, "_APP_DIR", str(app))
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    assert settings_manager._settings_dir() == str(tmp_path.joinpath("home", *sub))
    assert updater.install_kind() == "page"
    rel = updater.parse_release(_release_json(), "page", "ModbusReader")
    assert rel.version == "99.1.0" and not rel.asset_url        # nothing to run


def test_linux_honours_xdg_config_home(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "cfg"))
    assert settings_manager.user_data_dir() == str(tmp_path / "cfg" / "ModbusReader")


def test_file_argument_opens_a_project(tmp_path):
    import main
    p = tmp_path / "Линия 3.mbproj"
    p.write_text("{}", encoding="utf-8")
    assert main._file_argument(["ModbusReader.exe", str(p)]) == str(p)
    assert main._file_argument(["ModbusReader.exe", "--finish-update"]) == ""
    assert main._file_argument(["x", str(tmp_path / "missing.mbproj")]) == ""


# ── the window side ────────────────────────────────────────────────
@pytest.fixture()
def win(tmp_path, monkeypatch):
    from gui import main_window as gui_main
    monkeypatch.setattr(settings_manager, "SETTINGS_FILE",
                        str(tmp_path / "settings.json"), raising=False)
    w = gui_main.ModernScadaApp()
    yield w
    w._closing_for_update = True          # no prompts at teardown
    w.close()
    QApplication.processEvents()


def _wait(pred, s=5.0):
    end = time.monotonic() + s
    while time.monotonic() < end and not pred():
        QApplication.processEvents()
        time.sleep(0.01)
    return pred()


def test_a_source_checkout_never_checks_by_itself(win):
    ctl = win.update_ctl
    assert ctl.kind == "source"
    assert not ctl._timer.isActive() and ctl._checker is None


def test_manual_check_offers_the_release_and_skip_is_remembered(win, monkeypatch):
    from gui import update as gui_update
    rel = _rel()
    monkeypatch.setattr(updater, "fetch_latest", lambda **kw: rel)
    shown = []

    def fake_exec(dlg):
        shown.append(dlg)
        dlg.outcome = "skip"
        return 0
    monkeypatch.setattr(gui_update.UpdateDialog, "exec", fake_exec)
    win.update_ctl.check(manual=True)
    assert _wait(lambda: shown)
    assert win.settings["update_skip"] == "99.1.0"
    assert "99.1.0" in win.update_ctl.status_text
    # the automatic check now stays quiet about 99.1.0 …
    win.settings["update_auto"] = True
    win.update_ctl.check(manual=False)
    assert _wait(lambda: win.update_ctl._checker is None)
    assert len(shown) == 1
    # … but a manual one still shows it
    win.update_ctl.check(manual=True)
    assert _wait(lambda: len(shown) == 2)


def test_the_first_check_comes_right_after_start_up():
    from gui import update as gui_update
    assert gui_update.FIRST_CHECK_MS <= 2000


def test_an_automatic_check_never_opens_a_card(win, monkeypatch):
    """What an automatic check finds goes to the status bar, left of TX —
    the card opens on a click there, never by itself (a fresh install
    checks at once, over the first-launch guide; the user, 2026-10-29:
    «не на экране, а внизу справа, рядом с TX»)."""
    from gui import update as gui_update
    rel = _rel()
    monkeypatch.setattr(updater, "fetch_latest", lambda **kw: rel)
    shown = []

    def fake_exec(dlg):
        shown.append(dlg)
        dlg.outcome = "later"
        return 0
    monkeypatch.setattr(gui_update.UpdateDialog, "exec", fake_exec)
    win.settings["update_auto"] = True
    win.update_ctl.check(manual=False)
    chip = win.status_bar.update_chip
    assert _wait(lambda: chip.state == "offer")
    assert shown == [] and not win.update_ctl.busy
    assert rel.version in chip.text()
    chip.click()
    assert len(shown) == 1


def test_manual_check_answers_when_there_is_nothing_new(win, monkeypatch):
    from gui import update as gui_update
    monkeypatch.setattr(updater, "fetch_latest", lambda **kw: None)
    said = []
    monkeypatch.setattr(gui_update, "themed_info", lambda *a, **k: said.append(a))
    win.update_ctl.check(manual=True)
    assert _wait(lambda: said)
    assert said[0][2] == "success" and APP_VERSION in said[0][4]


def test_closing_during_a_check_neither_waits_nor_crashes(win, monkeypatch):
    """The check now starts right after launch, so «closed while the network
    has not answered yet» is common (no internet on a commissioning laptop).
    It used to wait 3 s and then destroy a running QThread — Qt aborts the
    process for that (exit 0xC0000409). The check must simply be let go."""
    import threading
    gate = threading.Event()
    started = []

    def stuck(**kw):
        started.append(threading.current_thread())
        gate.wait(10)
        return _rel()
    monkeypatch.setattr(updater, "fetch_latest", stuck)
    from gui import update as gui_update
    shown = []
    monkeypatch.setattr(gui_update.UpdateDialog, "exec",
                        lambda dlg: shown.append(dlg) or 0)
    win.settings["update_auto"] = True
    win.update_ctl.check(manual=False)
    assert _wait(lambda: started)
    assert started[0].daemon                   # never holds up the exit
    t0 = time.monotonic()
    win.update_ctl.shutdown()
    assert time.monotonic() - t0 < 0.5
    assert win.update_ctl._checker is None and not win.update_ctl.busy
    gate.set()                                 # the answer arrives after all…
    started[0].join(5)
    for _ in range(20):
        QApplication.processEvents()
        time.sleep(0.01)
    assert shown == [] and win.update_ctl._checker is None   # …nobody acts on it


def test_failed_check_is_explained_only_when_asked(win, monkeypatch):
    from gui import update as gui_update

    def boom(**kw):
        raise updater.UpdateError("offline", "no route")
    monkeypatch.setattr(updater, "fetch_latest", boom)
    said = []
    monkeypatch.setattr(gui_update, "themed_info", lambda *a, **k: said.append(a))
    win.settings["update_auto"] = True
    win.update_ctl.check(manual=False)
    assert _wait(lambda: win.update_ctl._checker is None)
    assert said == []
    win.update_ctl.check(manual=True)
    assert _wait(lambda: said)
    assert "no route" in said[0][4]


def test_dialog_downloads_and_hands_over(win, monkeypatch, tmp_path):
    from gui import update as gui_update
    rel = _rel()
    monkeypatch.setattr(updater, "can_replace", lambda p: True)
    monkeypatch.setattr(updater, "download",
                        lambda r, progress=None, cancelled=None: (progress(5, 10), str(tmp_path / "n.exe"))[1])
    dlg = gui_update.UpdateDialog(win.ctx, rel, "portable", win)
    assert dlg.btn_go.text() == win.t("updGo")
    dlg.show()
    dlg.btn_go.click()
    assert _wait(lambda: dlg.outcome == "install" and not dlg.isVisible())
    assert dlg.path == str(tmp_path / "n.exe")


def test_dialog_on_linux_or_macos_points_to_the_page(win):
    from gui import update as gui_update
    dlg = gui_update.UpdateDialog(win.ctx, _rel(), "page", win)
    assert dlg.lbl_note.text() == win.t("updPageHint")
    assert dlg.btn_go.text() == win.t("updOpenPage")
    dlg.btn_go.click()
    assert dlg.outcome == "page"


def test_dialog_from_source_points_to_the_page(win):
    from gui import update as gui_update
    dlg = gui_update.UpdateDialog(win.ctx, _rel(), "source", win)
    assert dlg.btn_go.text() == win.t("updOpenPage")
    dlg.btn_go.click()
    assert dlg.outcome == "page"


@pytest.mark.parametrize("writable", [True, False])
def test_an_all_users_install_warns_that_windows_will_ask(win, monkeypatch, writable):
    """Program Files is not writable without admin rights: its installer
    elevates itself, so the dialog says a UAC prompt is coming. A per-user
    install (writable folder) updates without one and says nothing of it."""
    from gui import update as gui_update
    monkeypatch.setattr(updater, "can_replace", lambda path: writable)
    dlg = gui_update.UpdateDialog(win.ctx, _rel(), "installed", win)
    note = dlg.lbl_note.text()
    assert win.t("updRestartNote") in note
    assert (win.t("updAdminNote") in note) is (not writable)
    assert dlg.btn_go.text() == win.t("updGo")            # still updates itself


def test_dialog_download_failure_offers_the_page(win, monkeypatch):
    from gui import update as gui_update

    def boom(r, progress=None, cancelled=None):
        raise updater.UpdateError("checksum", "SHA-256 mismatch")
    monkeypatch.setattr(updater, "can_replace", lambda p: True)
    monkeypatch.setattr(updater, "download", boom)
    dlg = gui_update.UpdateDialog(win.ctx, _rel(), "portable", win)
    dlg.show()
    dlg.btn_go.click()
    assert _wait(lambda: dlg.outcome == "page")
    assert dlg.isVisible() and dlg.btn_go.text() == win.t("updOpenPage")
    assert "SHA-256" in dlg.lbl_status.text()
    dlg.close()


def test_quit_for_update_starts_the_new_copy_then_closes(win, monkeypatch):
    started = []
    monkeypatch.setattr(updater, "start_detached", lambda args: started.append(args))
    quits = []
    monkeypatch.setattr(QApplication, "quit", staticmethod(lambda: quits.append(1)))
    win.show()
    assert win.quit_for_update(["new.exe", "--finish-update"])
    assert started == [["new.exe", "--finish-update"]] and quits
    assert not win.isVisible()


def test_quit_for_update_keeps_the_window_if_the_start_fails(win, monkeypatch):
    from gui import main_window as gui_main

    def boom(args):
        raise PermissionError(5, "Access is denied")
    monkeypatch.setattr(updater, "start_detached", boom)
    said = []
    monkeypatch.setattr(gui_main, "themed_info", lambda *a, **k: said.append(a))
    win.show()
    assert not win.quit_for_update(["new.exe"])
    assert win.isVisible() and said and not win._closing_for_update


def test_about_page_has_the_check_button(win, monkeypatch):
    win.resize(1300, 860)
    win.show()
    win._open_settings()
    QApplication.processEvents()
    dlg = win._overlay_page
    dlg.nav.setCurrentRow(dlg._page_keys.index("about"))
    QApplication.processEvents()
    calls = []
    monkeypatch.setattr(win.update_ctl, "check", lambda manual=False: calls.append(manual))
    assert dlg.btn_check_updates.text() == win.t("updCheckNow")
    dlg.btn_check_updates.click()
    assert calls == [True]
    win.update_ctl.status_changed.emit("XYZ")
    assert dlg.lbl_update.text() == "XYZ"
    win._close_overlay()


# ── calendar versions (tools/release.py) ───────────────────────────
def test_next_calendar_version():
    import datetime
    import importlib.util
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "tools", "release.py")
    spec = importlib.util.spec_from_file_location("release_tool", path)
    rel = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rel)
    oct16 = datetime.date(2026, 10, 16)
    assert rel.next_version("2.2.0", oct16) == "26.10.0"        # leaving SemVer
    assert rel.next_version("26.10.0", oct16) == "26.10.1"      # same month
    assert rel.next_version("26.10.4", datetime.date(2026, 11, 2)) == "26.11.0"
    assert rel.next_version("26.12.3", datetime.date(2027, 1, 5)) == "27.1.0"
    # the updater sees every step as newer
    chain = ["2.2.0", "26.10.0", "26.10.1", "26.11.0", "27.1.0"]
    assert all(updater.is_newer(b, a) for a, b in zip(chain, chain[1:]))


def test_update_notes_box_fits_its_text(win):
    """The notes were measured before the label had its width and font —
    the last line sat on the box's bottom edge."""
    from gui import update as gui_update
    rel = _rel(notes="• Чтение блоками: вся карта одним запросом\n"
                     "• Тревоги по порогам прямо в таблице\n"
                     "• Исправлено: Esc в редакторе после Alt+Tab")
    dlg = gui_update.UpdateDialog(win.ctx, rel, "installed", win)
    dlg.show()
    _wait(lambda: False, 0.2)
    sc, lbl = dlg._notes_sc, dlg._notes_lbl
    assert sc.viewport().height() >= lbl.heightForWidth(lbl.width()) + 18
    # …and it is not clipped by its container: the window grew with it
    wrap = dlg._notes_wrap
    assert sc.geometry().bottom() < wrap.height()
    assert dlg.height() >= dlg.sizeHint().height()
    dlg.close()


def test_first_launch_opens_the_demo_but_a_file_wins(tmp_path):
    import main
    p = tmp_path / "plant.mbproj"
    p.write_text("{}", encoding="utf-8")
    assert main.startup_document(["ModbusReader.exe"], first_run=True) == ("demo", "")
    assert main.startup_document(["ModbusReader.exe", str(p)], first_run=True) == ("project", str(p))
    assert main.startup_document(["ModbusReader.exe"], first_run=False) == (None, "")


def _release_tool(name="release_tool2"):
    import importlib.util
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "tools", "release.py")
    spec = importlib.util.spec_from_file_location(name, path)
    rel = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rel)
    return rel


def test_release_tool_writes_version_and_changelog(tmp_path):
    """tools/release.py turns «## [Не выпущено]» into the release heading,
    adds the tag link and moves the compare link — in a scratch copy."""
    rel = _release_tool()
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "version.py").write_text(
        'APP_VERSION = "26.10.0"\nRELEASE_DATE = "2026-10-16"\n', encoding="utf-8")
    (tmp_path / "README.md").write_text("# x\n", encoding="utf-8")
    (tmp_path / "CHANGELOG.md").write_text(
        "# История\n\n## [Не выпущено]\n\nГотовится к выпуску как 26.10.1.\n\n"
        "### Добавлено\n- что-то\n\n## [26.10.0] — 2026-10-20\n\n"
        "[Не выпущено]: https://github.com/Mercurrial/ModbusReader/compare/v26.10.0...HEAD\n"
        "[26.10.0]: https://github.com/Mercurrial/ModbusReader/releases/tag/v26.10.0\n",
        encoding="utf-8")
    rel.apply("26.10.1", "2026-10-21", root=str(tmp_path))
    v = (tmp_path / "app" / "version.py").read_text(encoding="utf-8")
    assert 'APP_VERSION = "26.10.1"' in v and 'RELEASE_DATE = "2026-10-21"' in v
    c = (tmp_path / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "## [26.10.1] — 2026-10-21\n\n### Добавлено" in c
    assert "## [Не выпущено]" not in c and "Готовится к выпуску" not in c
    assert "[26.10.1]: https://github.com/Mercurrial/ModbusReader/releases/tag/v26.10.1" in c
    assert "[26.10.0]: https://github.com/Mercurrial/ModbusReader/releases/tag/v26.10.0" in c
    assert "compare/v26.10.1...HEAD" in c
    assert c.index("[Не выпущено]:") < c.index("[26.10.1]:") < c.index("[26.10.0]:")
    rel.apply("26.10.1", "2026-10-22", root=str(tmp_path))     # re-run: new date
    c = (tmp_path / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "## [26.10.1] — 2026-10-22" in c and c.count("[26.10.1]:") == 1


def test_release_tool_validates_all_inputs_before_writing(tmp_path):
    rel = _release_tool()
    (tmp_path / "app").mkdir()
    version = tmp_path / "app" / "version.py"
    original = 'APP_VERSION = "26.10.4"\nRELEASE_DATE = "2026-10-28"\n'
    version.write_text(original, encoding="utf-8")
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text("## [26.10.4] — 2026-10-28\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="CHANGELOG"):
        rel.apply("26.11.0", "2026-11-23", root=str(tmp_path))
    assert version.read_text(encoding="utf-8") == original

    unreleased = "## [Не выпущено]\n\n- Новый выпуск.\n"
    changelog.write_text(unreleased, encoding="utf-8")
    with pytest.raises(FileNotFoundError, match="README.md"):
        rel.apply("26.11.0", "2026-11-23", root=str(tmp_path))
    assert changelog.read_text(encoding="utf-8") == unreleased
    assert version.read_text(encoding="utf-8") == original


def test_project_site_takes_the_version_from_the_app(tmp_path):
    """The site states the version search engines show (schema.org); it is
    read from app/version.py at build time, so a release cannot leave the
    site advertising an old one — and reading it must not import Qt."""
    import importlib.util
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "tools", "mkdocs_hooks.py")
    spec = importlib.util.spec_from_file_location("mkdocs_hooks", path)
    hooks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hooks)
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "version.py").write_text(
        '"""doc"""\nAPP_VERSION = "26.11.0"\nRELEASE_DATE = "2026-11-03"\n',
        encoding="utf-8")
    assert hooks.read_version(str(tmp_path)) == {
        "app_version": "26.11.0", "release_date": "2026-11-03"}
    from app.version import APP_VERSION, RELEASE_DATE
    assert hooks.read_version() == {"app_version": APP_VERSION,
                                    "release_date": RELEASE_DATE}


def test_project_site_dates_pages_by_their_last_commit(tmp_path):
    """The sitemap and the "updated" line carry a page's last commit, not
    the build day; without git the build keeps going on the build date."""
    import importlib.util
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "tools", "mkdocs_hooks.py")
    spec = importlib.util.spec_from_file_location("mkdocs_hooks_dates", path)
    hooks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hooks)
    assert hooks.human_date("2026-11-03", "ru") == "3 ноября 2026"
    assert hooks.human_date("2026-11-03", "en") == "November 3, 2026"
    dates = hooks.git_dates()
    if dates:                       # a checkout with history
        created, updated = dates["docs/index.md"]
        assert created <= updated
    assert hooks.git_dates(str(tmp_path)) == {}       # not a repository


def test_project_site_keeps_compressed_sitemap_in_sync(tmp_path):
    import gzip
    from tools.mkdocs_hooks import _sitemap_without_changefreq

    xml = tmp_path / "sitemap.xml"
    archive = tmp_path / "sitemap.xml.gz"
    data = b"<urlset>\n<url><loc>https://modbusreader.ru/</loc>\n<changefreq>daily</changefreq></url>\n</urlset>"
    xml.write_bytes(data)
    archive.write_bytes(gzip.compress(data))
    _sitemap_without_changefreq(str(tmp_path))
    assert b"changefreq" not in xml.read_bytes()
    assert gzip.decompress(archive.read_bytes()) == xml.read_bytes()


def test_project_site_faq_blocks_become_plain_questions_and_answers():
    """`??? question` blocks feed the page's schema.org FAQPage: the answer
    as plain text, links reduced to their words."""
    import importlib.util
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "tools", "mkdocs_hooks.py")
    spec = importlib.util.spec_from_file_location("mkdocs_hooks_faq", path)
    hooks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hooks)
    md = ('# Page\n\n??? question "Is it free?"\n    Yes. See **the'
          ' [licence](license.md)** and `GPL`.\n\n    Second paragraph.\n\n'
          '??? question "Second?"\n    No.\n\n## After\n')
    assert hooks.faq_entries(md) == [
        ("Is it free?", "Yes. See the licence and GPL. Second paragraph."),
        ("Second?", "No.")]
    assert hooks.faq_entries("# No questions\n") == []


def test_release_tool_moves_the_one_release_to_the_new_tag():
    """A tag per version, ONE release: the printed steps tag the version,
    replace the release's files and only then move it to the new tag — so a
    copy never sees the new number next to the old build — and never delete
    a tag."""
    import contextlib
    import io as _io
    import sys as _sys
    rel = _release_tool("release_tool3")
    out = _io.StringIO()
    argv = _sys.argv
    applied = []
    rel.apply = lambda *a, **k: applied.append(a)
    try:
        _sys.argv = ["release.py", "99.12.0"]
        with contextlib.redirect_stdout(out):
            rel.main()
    finally:
        _sys.argv = argv
    text = out.getvalue()
    assert applied and applied[0][0] == "99.12.0"
    assert 'git tag -a v99.12.0' in text and "git push origin main v99.12.0" in text
    # The Windows files are the ones CI built (and signed), not a local build.
    assert "build_installer.py" not in text
    up = text.index("gh release upload <cur> --clobber dist/ci/windows/ModbusReader-Setup.exe")
    ed = text.index("gh release edit <cur> --tag v99.12.0")
    assert up < ed
    assert "release create" not in text and "--delete" not in text and "tag -d" not in text
