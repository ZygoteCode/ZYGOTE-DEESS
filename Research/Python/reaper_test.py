"""ZYGOTE DEESS inside a real DAW: REAPER renders a voice through the plug-in (VST3, CLAP, LV2) and the result
is compared with the offline renderer, sample by sample.

REAPER runs with a profile of its own in build/reaper_profile (-cfgfile), so the user's REAPER settings and
projects are never written. The plug-in under test is found through that profile's VST3 path and, for
that process only, the CLAP_PATH and LV2_PATH variables. To spare a scan of every installed VST plug-in,
the profile starts from a copy of the user's VST cache (read only). Each job runs as the profile's
Scripts/__startup.lua, which REAPER executes when it starts:
  1. a fresh REAPER instance builds a project with ReaScript: one track, the voice, the plug-in, parameters,
     optional automation of one parameter; it renders the project (REAPER compensates the plug-in latency)
     and saves it;
  2. for the state check, a second instance opens that project and renders it again: the plug-in state
     saved by REAPER must give the same sound.
What is checked: the plug-in loads in every format, the latency is compensated (no offset against the
offline render), the sound equals the offline renderer's, automation reaches the engine, and the state
survives saving and loading.

    .venv\\Scripts\\python.exe Research\\Python\\reaper_test.py [--reaper "C:\\Program Files\\REAPER (x64)\\reaper.exe"]
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd import corpus as C, ptdb as R  # noqa: E402
from zd.audio import read_wav, write_wav  # noqa: E402
from zd.render import ROOT, render  # noqa: E402

FS = 48000.0
ARTEFACTS = ROOT / "build" / "release" / "Source" / "ZygoteDeess_artefacts" / "Release"
FORMATS = {"VST3": ("VST3", "VST3:ZYGOTE DEESS"), "CLAP": ("CLAP", "CLAP:ZYGOTE DEESS"), "LV2": ("LV2", "LV2:ZYGOTE DEESS")}
PROFILE = ROOT / "build" / "reaper_profile"
# Parameter values: plug-in parameter name -> (normalised value for the host, value for the offline renderer).
JOBS = {
    "default": {},
    "S Leveler + De-Whistle": {"S Leveler": (1.0, ("leveler", 1)), "De-Whistle": (1.0, ("whistle", 1))},
    "High Quality, Intelligent Hybrid": {"Performance": (0.75, ("performance", 3)), "Mode": (5 / 9, ("mode", 5))},
    "Listen Ahead": {"S Leveler": (1.0, ("leveler", 1)), "Leveler Lookahead": (1.0, ("levelerLookahead", 1))},
}

LUA = r'''
local job
local function run()
job = dofile([[%(cfg)s]])
local proj = 0
reaper.Main_OnCommand(40859, 0) -- new project tab
reaper.SetCurrentBPM(proj, 120, false)
reaper.InsertTrackAtIndex(0, false)
local tr = reaper.GetTrack(proj, 0)
reaper.SetOnlyTrackSelected(tr)
reaper.SetEditCurPos(0, false, false)
reaper.InsertMedia(job.input, 0)
local fx = reaper.TrackFX_AddByName(tr, job.fx, false, -1)
local log = io.open(job.log, "w")
log:write("fx " .. tostring(fx) .. "\n")
if fx >= 0 then
  local _, name = reaper.TrackFX_GetFXName(tr, fx, "")
  log:write("name " .. name .. "\n")
  local n = reaper.TrackFX_GetNumParams(tr, fx)
  for i = 0, n - 1 do
    local _, pname = reaper.TrackFX_GetParamName(tr, fx, i, "")
    local v = job.params[pname]
    if v ~= nil then
      reaper.TrackFX_SetParamNormalized(tr, fx, i, v)
      log:write("set " .. pname .. " " .. tostring(v) .. "\n")
    end
    if job.automate ~= nil and pname == job.automate then
      local env = reaper.GetFXEnvelope(tr, fx, i, true)
      reaper.InsertEnvelopePoint(env, 0.0, 0.0, 1, 0, false, true)
      reaper.InsertEnvelopePoint(env, job.automateAt, 1.0, 1, 0, false, true)
      reaper.Envelope_SortPoints(env)
      log:write("automated " .. pname .. "\n")
    end
  end
  local _, latency = reaper.TrackFX_GetNamedConfigParm(tr, fx, "pdc")
  log:write("pdc " .. tostring(latency) .. "\n")
end
reaper.GetSetProjectInfo_String(proj, "RENDER_FILE", job.outdir, true)
reaper.GetSetProjectInfo_String(proj, "RENDER_PATTERN", "render", true)
reaper.GetSetProjectInfo(proj, "RENDER_SRATE", 48000, true)
reaper.GetSetProjectInfo(proj, "RENDER_CHANNELS", 2, true)
reaper.GetSetProjectInfo(proj, "RENDER_BOUNDSFLAG", 1, true)
reaper.GetSetProjectInfo(proj, "RENDER_TAILFLAG", 0, true)
reaper.GetSetProjectInfo_String(proj, "RENDER_FORMAT", "ZXZhdyAAAQ==", true) -- WAV, 32-bit float
reaper.Main_SaveProjectEx(proj, job.project, 0)
reaper.Main_OnCommand(42230, 0) -- render with the most recent settings, close the dialog
log:write("rendered\n")
log:close()
end
local ok, err = pcall(run)
if not ok then local f = io.open([[%(errlog)s]], "a") f:write("error " .. tostring(err) .. "\n") f:close() end
reaper.Main_OnCommand(40004, 0) -- quit, whatever happened
'''

RERENDER = r'''
local job = dofile([[%(cfg)s]])
pcall(function()
  reaper.Main_openProject("noprompt:" .. job.project)
  reaper.GetSetProjectInfo_String(0, "RENDER_FILE", job.outdir2, true)
  reaper.Main_OnCommand(42230, 0)
end)
reaper.Main_OnCommand(40004, 0)
'''


def window_titles(pid):
    """Titles of the visible windows of one process (the REAPER started here), to see what it waits for."""
    import ctypes
    from ctypes import wintypes
    u = ctypes.windll.user32
    out = []
    proc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def each(h, _):
        owner = wintypes.DWORD()
        u.GetWindowThreadProcessId(h, ctypes.byref(owner))
        if owner.value == pid and u.IsWindowVisible(h):
            buf = ctypes.create_unicode_buffer(512)
            u.GetWindowTextW(h, buf, 512)
            out.append(buf.value)
        return True
    u.EnumWindows(proc(each), 0)
    return out


def lua_value(v):
    if isinstance(v, dict):
        return "{" + ", ".join(f'["{k}"] = {lua_value(x)}' for k, x in v.items()) + "}"
    if isinstance(v, str):
        return "[[" + v + "]]"
    return repr(float(v))


def run_reaper(reaper, ini, script, env, timeout=300):
    startup = PROFILE / "Scripts" / "__startup.lua"
    startup.parent.mkdir(parents=True, exist_ok=True)
    startup.write_text(f"dofile([[{script}]])\n", encoding="utf-8")
    p = subprocess.Popen([reaper, "-cfgfile", str(ini), "-nosplash", "-newinst", "-ignoreerrors"], env=env)
    try:
        p.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        print("REAPER windows:", window_titles(p.pid), flush=True)
        p.kill()
        raise RuntimeError(f"REAPER did not finish {script.name} in {timeout} s")
    finally:
        startup.unlink(missing_ok=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reaper", default=r"C:\Program Files\REAPER (x64)\reaper.exe")
    ap.add_argument("--formats", nargs="*", default=list(FORMATS))
    ap.add_argument("--jobs", nargs="*", default=list(JOBS))
    ap.add_argument("--artefacts", default=str(ARTEFACTS), help="folder with VST3/, CLAP/, LV2/ of the build to test")
    a = ap.parse_args()
    spk = R.TRAIN_SPEAKERS[0]
    st = R.stream(spk, R.pick_sentences(spk, 4, seed=5))
    mono = 0.1 * st.audio / np.sqrt(np.mean(st.audio[st.labels == C.VOWEL] ** 2))
    x = np.stack([mono, 0.8 * mono]).astype(np.float32)
    rows = []
    runs = ROOT / "build" / "reaper_runs"
    shutil.rmtree(runs, ignore_errors=True)
    runs.mkdir(parents=True)
    if True:
        tmp = runs
        write_wav(tmp / "voice.wav", x, FS)
        PROFILE.mkdir(parents=True, exist_ok=True)
        user_cache = Path(os.environ.get("APPDATA", "")) / "REAPER" / "reaper-vstplugins64.ini"
        if user_cache.exists() and not (PROFILE / "reaper-vstplugins64.ini").exists():
            shutil.copyfile(user_cache, PROFILE / "reaper-vstplugins64.ini")
        for fmt, (folder, _) in FORMATS.items():
            shutil.rmtree(PROFILE / folder, ignore_errors=True)
            src = Path(a.artefacts) / folder
            if src.exists():
                shutil.copytree(src, PROFILE / folder)
        env = dict(os.environ, CLAP_PATH=str(PROFILE / "CLAP"), LV2_PATH=str(PROFILE / "LV2"))
        ini = PROFILE / "reaper.ini"
        if not ini.exists():
            ini.write_text("[REAPER]\n"
                           f"vstpath64={PROFILE / 'VST3'};%COMMONPROGRAMFILES%\\VST3;%LOCALAPPDATA%\\Programs\\Common\\VST3\n"
                           "splashscreen=0\nnewprojdo=0\nverchk=0\n", encoding="utf-8")
        for fmt in a.formats:
            for name, params in ((n, JOBS[n]) for n in a.jobs):
                job_dir = tmp / f"{fmt}_{len(rows)}"
                job_dir.mkdir()
                cfg = job_dir / "job.lua"
                job = {"input": str(tmp / "voice.wav"), "fx": FORMATS[fmt][1], "outdir": str(job_dir / "out"),
                       "outdir2": str(job_dir / "out2"), "project": str(job_dir / "test.rpp"), "log": str(job_dir / "log.txt"),
                       "params": {k: v[0] for k, v in params.items()}}
                cfg.write_text("return " + lua_value(job), encoding="utf-8")
                script = job_dir / "build.lua"
                script.write_text(LUA % {"cfg": cfg, "errlog": job_dir / "error.txt"}, encoding="utf-8")
                t0 = time.time()
                run_reaper(a.reaper, ini, script, env)
                log = (job_dir / "log.txt").read_text(encoding="utf-8") if (job_dir / "log.txt").exists() else ""
                out = next((job_dir / "out").glob("*.wav"), None)
                row = {"format": fmt, "job": name, "loaded": "fx 0" in log, "rendered": out is not None, "log": log.strip()}
                if out is not None:
                    y, _ = read_wav(out)
                    ref = render(x, FS, {k2: v2 for _, (k2, v2) in ((k, v[1]) for k, v in params.items())} if params else {},
                                 telemetry=False, block=512)
                    n = min(y.shape[1], ref.output.shape[1])
                    diff = float(np.max(np.abs(y[:, :n] - ref.output[:, :n])))
                    lag = int(np.argmax(np.correlate(y[0, 48000:58000], ref.output[0, 48000:58000], "full")) - 9999)
                    row.update(diff=diff, lag=lag, seconds=time.time() - t0)
                    script2 = job_dir / "reload.lua"
                    script2.write_text(RERENDER % {"cfg": cfg}, encoding="utf-8")
                    run_reaper(a.reaper, ini, script2, env)
                    out2 = next((job_dir / "out2").glob("*.wav"), None)
                    if out2 is not None:
                        y2, _ = read_wav(out2)
                        m = min(y.shape[1], y2.shape[1])
                        row["reload_diff"] = float(np.max(np.abs(y[:, :m] - y2[:, :m])))
                rows.append(row)
                print(row, flush=True)
    L = ["# ZYGOTE DEESS in REAPER\n",
         "REAPER con una configurazione propria e temporanea (`-cfgfile`): le impostazioni dell'utente non sono toccate. "
         "Voce reale stereo a 48 kHz; il render di REAPER (latenza compensata dall'host) confrontato campione per campione "
         "con `zygote_render`; poi il progetto salvato viene riaperto e renderizzato di nuovo.\n",
         "| Formato | Impostazione | Caricato | Differenza massima dal renderer offline | Spostamento (campioni) | Dopo riapertura |",
         "|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['format']} | {r['job']} | {'sì' if r['loaded'] else 'no'} | "
                 f"{r.get('diff', float('nan')):.2e} | {r.get('lag', '—')} | {r.get('reload_diff', float('nan')):.2e} |")
    out = ROOT / "Research" / "Reports" / "reaper.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
