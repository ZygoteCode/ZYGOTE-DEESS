"""ZYGOTE DEESS inside a real DAW: REAPER renders a voice through the VST3 and the result is compared with the
offline renderer, sample by sample.

REAPER runs on a profile of its own in build/reaper_profile (-cfgfile): the user's REAPER settings and
projects are never written, no audio device is opened. It runs on a Windows desktop of its own that is never
shown, so no window, question or focus change reaches the person at the computer; what REAPER asks there
is answered by this script. The plug-in under test is found through that profile's VST3 path. To spare a scan
of every installed plug-in the profile starts from a copy of the user's VST cache. REAPER always scans the system
VST3 folder too, and of two files with the same name it may take the released version installed there: the copy
under test has a file name of its own, the installed one is hidden, and the file really loaded is checked. Each job runs as the
profile's Scripts/__startup.lua, which REAPER executes when it starts:
  1. it builds a project: one track, the voice, the plug-in, its parameters, optionally the automation of
     one parameter; it saves the project and renders it (REAPER compensates the plug-in latency);
  2. a second REAPER opens that project and renders it again: the plug-in state saved by REAPER must give
     the same sound.
What is checked: the plug-in loads, the latency is compensated (no offset against the offline render), the
sound equals the offline renderer's, automation reaches the engine, and the state survives saving and loading.

    .venv\\Scripts\\python.exe Research\\Python\\reaper_test.py [--jobs name ...] [--artefacts folder]
"""
from __future__ import annotations

import argparse
import ctypes
import os
import shutil
import subprocess
import sys
import threading
import time
from ctypes import wintypes
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd import corpus as C, ptdb as R  # noqa: E402
from zd.audio import read_wav, write_wav  # noqa: E402
from zd.render import ROOT, render  # noqa: E402

FS = 48000.0
ARTEFACTS = ROOT / "build" / "release" / "Source" / "ZygoteDeess_artefacts" / "Release"
PROFILE = ROOT / "build" / "reaper_profile"
RUNS = ROOT / "build" / "reaper_runs"
PLUGIN = "VST3:ZYGOTE DEESS"
BUNDLE, UNDER_TEST = "ZYGOTE DEESS.vst3", "ZYGOTE DEESS under test.vst3"
AUTOMATE_AT = 4.0
# name -> plug-in parameter: (normalised value for the host, (offline id, value)); "automate": switched on at AUTOMATE_AT
JOBS = {
    "di serie": {},
    "S Leveler + De-Whistle": {"S Leveler": (1.0, ("leveler", 1)), "De-Whistle": (1.0, ("whistle", 1))},
    "High Quality, Intelligent Hybrid": {"Performance": (0.75, ("performance", 3)), "Mode": (5 / 9, ("mode", 5))},
    "Listen Ahead": {"S Leveler": (1.0, ("leveler", 1)), "Listen Ahead": (1.0, ("levelerLookahead", 1))},
    "Neural": {"Engine": (0.5, ("engine", 1))},
    "Neural, Zero Latency": {"Engine": (0.5, ("engine", 1)), "Performance": (0.0, ("performance", 0))},
    "Studio": {"Engine": (1.0, ("engine", 2))},
    "automazione": {"automate": "S Leveler"},
}

LUA = r'''
local job, log, tr, fx
local function say(s) log:write(s .. "\n") log:flush() end
local function settings(folder) -- of the render; saved with the project, so the reopened one renders in float too
  reaper.GetSetProjectInfo_String(0, "RENDER_FILE", folder, true)
  reaper.GetSetProjectInfo_String(0, "RENDER_PATTERN", "render", true)
  reaper.GetSetProjectInfo(0, "RENDER_SRATE", 48000, true)
  reaper.GetSetProjectInfo(0, "RENDER_CHANNELS", 2, true)
  reaper.GetSetProjectInfo(0, "RENDER_BOUNDSFLAG", 1, true)
  reaper.GetSetProjectInfo(0, "RENDER_TAILFLAG", 0, true)
  reaper.GetSetProjectInfo_String(0, "RENDER_FORMAT", "ZXZhdyAAAQ==", true) -- WAV, 32-bit float
end
local function run()
  job = dofile([[%(cfg)s]])
  log = io.open(job.log, "w")
  assert(reaper.CountTracks(0) == 0, "the project is not empty")
  reaper.GetSetProjectInfo(0, "PROJECT_SRATE", 48000, true)
  reaper.GetSetProjectInfo(0, "PROJECT_SRATE_USE", 1, true)
  reaper.InsertTrackAtIndex(0, false)
  tr = reaper.GetTrack(0, 0)
  reaper.SetOnlyTrackSelected(tr)
  reaper.SetEditCurPos(0, false, false)
  reaper.InsertMedia(job.input, 0)
  say("items " .. reaper.CountTrackMediaItems(tr))
  local item = reaper.GetTrackMediaItem(tr, 0)
  for _, key in ipairs({ "D_FADEINLEN", "D_FADEOUTLEN" }) do -- REAPER fades every new item: not our business here
    reaper.SetMediaItemInfo_Value(item, key, 0)
    reaper.SetMediaItemInfo_Value(item, key .. "_AUTO", -1)
  end
  fx = reaper.TrackFX_AddByName(tr, job.fx, false, -1)
  say("fx " .. tostring(fx))
  if fx >= 0 then
    local _, name = reaper.TrackFX_GetFXName(tr, fx, "")
    say("name " .. name)
    for i = 0, reaper.TrackFX_GetNumParams(tr, fx) - 1 do
      local _, pname = reaper.TrackFX_GetParamName(tr, fx, i, "")
      if job.params[pname] ~= nil then
        reaper.TrackFX_SetParamNormalized(tr, fx, i, job.params[pname])
        say("set " .. pname .. " " .. tostring(reaper.TrackFX_GetParamNormalized(tr, fx, i)))
      end
      if job.automate == pname then
        local env = reaper.GetFXEnvelope(tr, fx, i, true)
        reaper.InsertEnvelopePoint(env, 0.0, 0.0, 1, 0, false, true)
        reaper.InsertEnvelopePoint(env, job.at, 1.0, 1, 0, false, true)
        reaper.Envelope_SortPoints(env)
        say("automated " .. pname)
      end
    end
  end
end
local function finish()
  settings(job.outdir)
  reaper.Main_SaveProjectEx(0, job.project, 8) -- 8: this becomes the project's file
  say("saved")
  if fx >= 0 then
    reaper.Main_OnCommand(42230, 0) -- render with the most recent settings, close the dialog
    local _, pdc = reaper.TrackFX_GetNamedConfigParm(tr, fx, "pdc")
    say("pdc " .. tostring(pdc))
    say("rendered")
  end
end
'''
RERENDER = r'''
local job, log
local function run()
  job = dofile([[%(cfg)s]])
  reaper.Main_openProject("noprompt:" .. job.project)
end
local function finish()
  reaper.GetSetProjectInfo_String(0, "RENDER_FILE", job.outdir2, true)
  reaper.Main_OnCommand(42230, 0)
end
'''
# Two seconds after the start (its own dialogs are gone by then), one more between the settings and the save, as for
# a person, then quit without asking to save.
WHEN = r'''
local t0, step, steps = reaper.time_precise(), 1, { run, finish }
local function wait()
  if reaper.time_precise() - t0 < (step == 1 and 2.0 or 1.0) then reaper.defer(wait) return end
  local ok, err = pcall(steps[step])
  if ok and steps[step + 1] then step, t0 = step + 1, reaper.time_precise() reaper.defer(wait) return end
  if not ok then local f = io.open([[%(err)s]], "w") f:write(tostring(err)) f:close() end
  reaper.Main_SaveProjectEx(0, [[%(scratch)s]], 8) -- nothing unsaved: REAPER has no question to ask
  reaper.Main_OnCommand(40004, 0)
end
wait()
'''


DESKTOP = "ZygoteReaperTest"
NO = 7  # IDNO
# What REAPER may ask, and the answer: no audio device, nothing to save.
ANSWERS = {"audio device": NO, "Save project": NO, "save changes": NO}


class Startup(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("reserved", wintypes.LPWSTR), ("desktop", wintypes.LPWSTR), ("title", wintypes.LPWSTR)] + [
        (n, wintypes.DWORD) for n in ("x", "y", "w", "h", "cx", "cy", "fill", "flags")] + [
        ("show", wintypes.WORD), ("cb2", wintypes.WORD), ("r2", ctypes.c_void_p), ("i", wintypes.HANDLE), ("o", wintypes.HANDLE), ("e", wintypes.HANDLE)]


class Process(ctypes.Structure):
    _fields_ = [("process", wintypes.HANDLE), ("thread", wintypes.HANDLE), ("pid", wintypes.DWORD), ("tid", wintypes.DWORD)]


user32, kernel32 = ctypes.WinDLL("user32", use_last_error=True), ctypes.WinDLL("kernel32", use_last_error=True)
user32.CreateDesktopW.restype = wintypes.HANDLE
user32.CreateDesktopW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p]
user32.SetThreadDesktop.argtypes = user32.CloseDesktop.argtypes = [wintypes.HANDLE]
ENUM = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
user32.EnumDesktopWindows.argtypes = [wintypes.HANDLE, ENUM, wintypes.LPARAM]
user32.EnumChildWindows.argtypes = [wintypes.HWND, ENUM, wintypes.LPARAM]
user32.EnumWindows.argtypes = [ENUM, wintypes.LPARAM]
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]


class Module(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("id", wintypes.DWORD), ("pid", wintypes.DWORD), ("u1", wintypes.DWORD), ("u2", wintypes.DWORD),
                ("base", ctypes.c_void_p), ("bytes", wintypes.DWORD), ("handle", wintypes.HMODULE), ("name", wintypes.WCHAR * 256),
                ("path", wintypes.WCHAR * 260)]


kernel32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
kernel32.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
kernel32.Module32FirstW.argtypes = kernel32.Module32NextW.argtypes = [wintypes.HANDLE, ctypes.POINTER(Module)]


def plugin_files(pid):
    """The files of ZYGOTE DEESS, installed or under test, that the process has loaded."""
    snapshot = kernel32.CreateToolhelp32Snapshot(0x18, pid)  # TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32
    module, found = Module(size=ctypes.sizeof(Module)), set()
    more = kernel32.Module32FirstW(snapshot, ctypes.byref(module))
    while more:
        if Path(module.path).name in (BUNDLE, UNDER_TEST):
            found.add(module.path)
        more = kernel32.Module32NextW(snapshot, ctypes.byref(module))
    kernel32.CloseHandle(snapshot)
    return found


def hide_installed(cache):
    """Enters the installed ZYGOTE DEESS in the profile's VST cache as a file already seen that holds no plug-in."""
    lines = cache.read_text(encoding="utf-8", errors="surrogateescape").splitlines() if cache.exists() else ["[vstcache]"]
    lines = [line for line in lines if not line.startswith("ZYGOTE_DEESS")]
    system = Path(os.environ["COMMONPROGRAMFILES"]) / "VST3"
    for bundle in [b for depth in ("", "*/", "*/*/") for b in system.glob(depth + BUNDLE)]:
        dll = bundle / "Contents" / "x86_64-win" / BUNDLE
        if dll.exists():
            stamp = dll.stat().st_mtime_ns // 100 + 116444736000000000  # as a FILETIME
            lines.insert(lines.index("[vstcache]") + 1, f"ZYGOTE_DEESS.vst3={stamp.to_bytes(8, 'little').hex().upper()}")
    cache.write_text("\n".join(lines) + "\n", encoding="utf-8", errors="surrogateescape")


def on_screen(pid):
    """True if the process has a visible window on the desktop of the person at the computer. It never should."""
    found = []

    def each(h, _):
        owner = wintypes.DWORD()
        user32.GetWindowThreadProcessId(h, ctypes.byref(owner))
        if owner.value == pid and user32.IsWindowVisible(h):
            found.append(h)
        return True
    user32.EnumWindows(ENUM(each), 0)
    return bool(found)


def answer_dialogs(desk, stop, seen):
    """Runs on the hidden desktop next to REAPER and answers its questions (messages do not cross desktops)."""
    user32.SetThreadDesktop(desk)

    def text(h, call=user32.GetWindowTextW):
        b = ctypes.create_unicode_buffer(600)
        call(h, b, 600)
        return b.value

    def each(h, _):
        if user32.IsWindowVisible(h) and text(h, user32.GetClassNameW) == "#32770":
            kids = []
            user32.EnumChildWindows(h, ENUM(lambda k, _: kids.append(text(k)) or True), 0)
            words = text(h) + " | " + " | ".join(k for k in kids if k)
            reply = next((v for k, v in ANSWERS.items() if k in words), None)
            if reply is not None:
                user32.PostMessageW(h, 0x0111, reply, 0)  # WM_COMMAND
            if words not in seen:
                seen.append(words)
        return True
    while not stop.is_set():
        user32.EnumDesktopWindows(desk, ENUM(each), 0)
        stop.wait(0.2)


def run_reaper(reaper, body, values, job_dir, timeout=240):
    startup = PROFILE / "Scripts" / "__startup.lua"
    startup.parent.mkdir(parents=True, exist_ok=True)
    values = dict(values, err=job_dir / "error.txt", scratch=job_dir / "scratch.rpp")
    startup.write_text(body % values + WHEN % values, encoding="utf-8")
    env = dict(os.environ)
    block = ctypes.create_unicode_buffer("".join(f"{k}={v}\0" for k, v in sorted(env.items(), key=lambda kv: kv[0].upper())) + "\0")
    desk = user32.CreateDesktopW(DESKTOP, None, None, 0, 0x10000000, None)  # GENERIC_ALL
    if not desk:
        raise RuntimeError("no hidden desktop: not starting REAPER on the visible one")
    si, pi = Startup(desktop=DESKTOP), Process()
    si.cb = ctypes.sizeof(si)
    line = ctypes.create_unicode_buffer(subprocess.list2cmdline(
        [reaper, "-cfgfile", str(PROFILE / "reaper.ini"), "-nosplash", "-newinst", "-new", "-ignoreerrors"]))
    if not kernel32.CreateProcessW(None, line, None, None, False, 0x400, block, None, ctypes.byref(si), ctypes.byref(pi)):
        raise RuntimeError(f"REAPER did not start: error {ctypes.get_last_error()}")
    seen, stop, files = [], threading.Event(), set()
    watcher = threading.Thread(target=answer_dialogs, args=(desk, stop, seen), daemon=True)
    watcher.start()

    def close(why):
        subprocess.run(["taskkill", "/PID", str(pi.pid), "/T", "/F"], capture_output=True)  # this REAPER and its scanners
        raise RuntimeError(f"{why}; it asked: {seen}")
    try:
        end = time.time() + timeout
        while kernel32.WaitForSingleObject(pi.process, 250) != 0:
            files |= plugin_files(pi.pid)
            if on_screen(pi.pid):
                close("REAPER showed a window on the visible desktop: stopped")
            if time.time() > end:
                close(f"REAPER did not finish in {timeout} s")
    finally:
        stop.set()
        watcher.join(5)
        startup.unlink(missing_ok=True)
        for h in (pi.thread, pi.process):
            kernel32.CloseHandle(h)
        user32.CloseDesktop(desk)
    if (job_dir / "error.txt").exists():
        raise RuntimeError("script error: " + (job_dir / "error.txt").read_text(encoding="utf-8", errors="replace"))
    if not files or any(PROFILE not in Path(f).parents for f in files):
        raise RuntimeError(f"REAPER did not load the copy under test but {sorted(files) or 'nothing'}")
    return seen


def lua_table(d):
    def value(v):
        return lua_table(v) if isinstance(v, dict) else "[[" + v + "]]" if isinstance(v, str) else repr(float(v))
    return "{" + ", ".join(f'["{k}"] = {value(v)}' for k, v in d.items()) + "}"


def one(reaper, name, spec, x, job_dir):
    job_dir.mkdir(parents=True)
    params = {k: v for k, v in spec.items() if k != "automate"}
    job = {"input": str(RUNS / "voice.wav"), "fx": PLUGIN, "outdir": str(job_dir / "out"), "outdir2": str(job_dir / "out2"),
           "project": str(job_dir / "test.rpp"), "log": str(job_dir / "log.txt"), "params": {k: v[0] for k, v in params.items()},
           "at": AUTOMATE_AT}
    if "automate" in spec:
        job["automate"] = spec["automate"]
    cfg = job_dir / "job.lua"
    cfg.write_text("return " + lua_table(job), encoding="utf-8")
    run_reaper(reaper, LUA, {"cfg": cfg}, job_dir)
    log = (job_dir / "log.txt").read_text(encoding="utf-8") if (job_dir / "log.txt").exists() else ""
    row = {"job": name, "loaded": "fx 0" in log, "log": " / ".join(log.split("\n")).strip(" /"),
           "missing": [k for k in params if f"set {k} " not in log]}
    out = next(iter(sorted((job_dir / "out").glob("*.wav"))), None)
    if out is None:
        return row
    y = read_wav(out)[1]
    offline = render(x, FS, dict(v[1] for v in params.values()), telemetry=False, block=512)
    ref = offline.output
    n = min(y.shape[1], ref.shape[1])
    a, b = y[:, :n], ref[:, :n]
    k = slice(48000, 58000)
    row["lag"] = int(np.argmax(np.correlate(a[0, k], b[0, k], "full")) - 9999)
    if "automate" in spec:
        cut = int((AUTOMATE_AT - 0.2) * FS)
        row["diff"] = float(np.max(np.abs(a[:, :cut] - b[:, :cut])))
        late = slice(int((AUTOMATE_AT + 0.5) * FS), n)
        row["changed"] = float(10 * np.log10(np.mean((a[:, late] - b[:, late]) ** 2) / np.mean(b[:, late] ** 2) + 1e-20))
    else:
        row["diff"] = float(np.max(np.abs(a - b)))
    run_reaper(reaper, RERENDER, {"cfg": cfg}, job_dir)
    again = next(iter(sorted((job_dir / "out2").glob("*.wav"))), None)
    if again is not None:
        z = read_wav(again)[1]
        z, against = z[:, :n], a if "automate" in spec else b
        row["reload"] = float(np.max(np.abs(z - against[:, : z.shape[1]])))
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reaper", default=r"C:\Program Files\REAPER (x64)\reaper.exe")
    ap.add_argument("--jobs", nargs="*", default=list(JOBS))
    ap.add_argument("--artefacts", default=str(ARTEFACTS), help="folder with the VST3/ of the build to test")
    ap.add_argument("--no-report", action="store_true")
    a = ap.parse_args()
    spk = R.TRAIN_SPEAKERS[0]
    st = R.stream(spk, R.pick_sentences(spk, 4, seed=5))
    mono = 0.1 * st.audio / np.sqrt(np.mean(st.audio[st.labels == C.VOWEL] ** 2))
    x = np.stack([mono, 0.8 * mono]).astype(np.float32)
    shutil.rmtree(RUNS, ignore_errors=True)
    RUNS.mkdir(parents=True)
    write_wav(RUNS / "voice.wav", x, FS)
    PROFILE.mkdir(parents=True, exist_ok=True)
    cache = Path(os.environ.get("APPDATA", "")) / "REAPER" / "reaper-vstplugins64.ini"
    if cache.exists() and not (PROFILE / cache.name).exists():
        shutil.copyfile(cache, PROFILE / cache.name)
    shutil.rmtree(PROFILE / "VST3", ignore_errors=True)
    copy = shutil.copytree(Path(a.artefacts) / "VST3" / BUNDLE, PROFILE / "VST3" / UNDER_TEST)
    (copy / "Contents" / "x86_64-win" / BUNDLE).rename(copy / "Contents" / "x86_64-win" / UNDER_TEST)
    hide_installed(PROFILE / cache.name)
    nothing = PROFILE / "nothing"  # the other kinds of plug-in REAPER would look for at every start
    nothing.mkdir(exist_ok=True)
    (PROFILE / "reaper.ini").write_text(
        f"[REAPER]\nvstpath64={PROFILE / 'VST3'};%COMMONPROGRAMFILES%\\VST3;%LOCALAPPDATA%\\Programs\\Common\\VST3\n"
        f"clap_path_win64={nothing}\nlv2path_win64={nothing}\nsplashscreen=0\nnewprojdo=0\nverchk=0\n", encoding="utf-8")
    rows = []
    for name in a.jobs:
        try:
            rows.append(one(a.reaper, name, JOBS[name], x, RUNS / f"job_{len(rows)}"))
        except RuntimeError as e:
            rows.append({"job": name, "loaded": False, "log": str(e), "missing": []})
        print(rows[-1], flush=True)
    num = lambda r, k: f"{r[k]:.1e}" if k in r else "—"
    L = ["# ZYGOTE DEESS in REAPER\n",
         f"REAPER con un profilo suo (`-cfgfile`), senza scheda audio; {x.shape[1] / FS:.0f} s di voce reale stereo a 48 kHz. Il render di "
         "REAPER, con la latenza compensata dall'host, è confrontato campione per campione con `zygote_render`; poi il progetto salvato "
         "viene riaperto in un altro REAPER, renderizzato e confrontato allo stesso modo. Ampiezza 1 = fondo scala.\n",
         "| Impostazione | Caricato | Spostamento (campioni) | Differenza massima dal renderer | La stessa, progetto riaperto |",
         "|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['job']} | {'sì' if r['loaded'] else 'no'} | {r.get('lag', '—')} | {num(r, 'diff')} | {num(r, 'reload')} |")
    auto = [r for r in rows if "changed" in r]
    if auto:
        L += ["", f"*Automazione*: S Leveler acceso da un inviluppo di REAPER a {AUTOMATE_AT:.0f} s. Prima di quel punto il suono è quello "
              "delle impostazioni di serie (colonna della differenza), dopo cambia: "
              f"la differenza dal suono di serie sale a {auto[0]['changed']:.0f} dB rispetto al segnale. La colonna del progetto riaperto lo "
              "confronta qui con il primo render."]
    if not a.no_report:
        (ROOT / "Research" / "Reports" / "reaper.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
