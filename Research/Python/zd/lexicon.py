"""Sentence texts of PTDB-TUG (TIMIT prompts) and their pronunciations from CMUdict.

Local files only, never redistributed with the project:
  Research/Datasets/cmudict/cmudict.dict   CMU Pronouncing Dictionary (BSD-style licence)
  ../ZYGOTE-TUNE/Research/Datasets/PTDB-TUG/DOCUMENTATION/TIMIT-PROMPTS.txt

A pronunciation is a list of acoustic units for the aligner (zd/align.py). Units are the ARPABET
phones without stress, except that stops and affricates are split into a closure and a release,
because the detector must tell a stop burst (short, may look like /s/) from the silence before it:
  P T K  -> cl  + P T K        B D G -> vcl + B D G        CH -> cl + CH      JH -> vcl + JH
Releases are optional (unreleased stops) and intervocalic T / D may be a flap (DX). T and D before R
get their own release units (TR, DR): English /tr dr/ are affricated, half-way between a burst and
/sh/, so they are aligned but not used as examples of either class. Pauses are silence (SIL) with any
number of breaths or mouth noises (BR).
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CMUDICT = ROOT / "Research" / "Datasets" / "cmudict" / "cmudict.dict"
PTDB = ROOT.parent / "ZYGOTE-TUNE" / "Research" / "Datasets" / "PTDB-TUG"

VOWELS = {"AA", "AE", "AH", "AO", "AW", "AY", "EH", "ER", "EY", "IH", "IY", "OW", "OY", "UH", "UW"}
SONORANTS = {"L", "R", "M", "N", "NG", "W", "Y"}
SIBILANTS = {"S", "Z", "SH", "ZH", "CH", "JH"}
NONSIBILANTS = {"F", "V", "TH", "DH", "HH"}
VOICELESS_STOPS = {"P", "T", "K"}
VOICED_STOPS = {"B", "D", "G"}
STOPS = VOICELESS_STOPS | VOICED_STOPS
CLOSURES = {"cl", "vcl"}
UNITS = sorted(VOWELS | SONORANTS | SIBILANTS | NONSIBILANTS | STOPS) + ["TR", "DR", "cl", "vcl", "DX", "SIL", "BR"]

# Words of the prompts that are not in CMUdict, transcribed by hand for this project.
EXTRA: dict[str, list[str]] = {
    "andrei's": ["AA N D R EY Z", "AE N D R EY Z", "AA N D R EY IY Z"],
    "autofluorescence": ["AO T OW F L UH R EH S AH N S", "AO T OW F L AO R EH S AH N S"],
    "cap'n": ["K AE P AH N", "K AE P N"],
    "castorbeans": ["K AE S T ER B IY N Z"],
    "chorused": ["K AO R AH S T"],
    "demineralization": ["D IY M IH N ER AH L AH Z EY SH AH N", "D IY M IH N ER AH L AY Z EY SH AH N"],
    "eventualities": ["IH V EH N CH UW AE L AH T IY Z", "IY V EH N CH UW AE L IH T IY Z"],
    "exhusband": ["EH K S HH AH Z B AH N D"],
    "fasciculations": ["F AH S IH K Y AH L EY SH AH N Z", "F AE S IH K Y UW L EY SH AH N Z"],
    "geocentricism": ["JH IY OW S EH N T R AH S IH Z AH M"],
    "herdin": ["HH ER D IH N", "HH ER D AH N"],
    "infuriation": ["IH N F Y UH R IY EY SH AH N"],
    "micrometeorite": ["M AY K R OW M IY T IY ER AY T", "M AY K R OW M IY T IY AO R AY T"],
    "micrometeorites": ["M AY K R OW M IY T IY ER AY T S", "M AY K R OW M IY T IY AO R AY T S"],
    "morphophonemic": ["M AO R F OW F AH N IY M IH K", "M AO R F AH F AH N IY M IH K"],
    "mournfully": ["M AO R N F AH L IY"],
    "nihilistic": ["N AY AH L IH S T IH K", "N IY HH AH L IH S T IH K"],
    "nonsystematic": ["N AA N S IH S T AH M AE T IH K"],
    "preprepared": ["P R IY P R IY P EH R D", "P R IY P R AH P EH R D"],
    "radiosterilization": ["R EY D IY OW S T EH R AH L AH Z EY SH AH N", "R EY D IY OW S T EH R AH L AY Z EY SH AH N"],
    "responsively": ["R IY S P AA N S IH V L IY", "R AH S P AA N S IH V L IY"],
    "reupholstering": ["R IY AH P OW L S T ER IH NG", "R IY AH P HH OW L S T ER IH NG"],
    "smolderingly": ["S M OW L D ER IH NG L IY"],
    "somebody'll": ["S AH M B AA D IY AH L", "S AH M B AH D IY AH L"],
    "stirrin": ["S T ER IH N", "S T ER AH N"],
    "traditionalism": ["T R AH D IH SH AH N AH L IH Z AH M"],
    "understandingly": ["AH N D ER S T AE N D IH NG L IY"],
    "unmagnified": ["AH N M AE G N AH F AY D"],
    "unwaveringly": ["AH N W EY V ER IH NG L IY"],
    "utopianism": ["Y UW T OW P IY AH N IH Z AH M"],
    "weatherstrip": ["W EH DH ER S T R IH P"],
}


@lru_cache(maxsize=1)
def cmudict() -> dict[str, list[tuple[str, ...]]]:
    d: dict[str, list[tuple[str, ...]]] = {}
    with open(CMUDICT, encoding="ascii") as f:
        for line in f:
            line = line.split("#", 1)[0].split()
            if len(line) < 2:
                continue
            word = re.sub(r"\(\d+\)$", "", line[0])
            phones = tuple(re.sub(r"\d", "", p) for p in line[1:])
            if phones not in d.setdefault(word, []):
                d[word].append(phones)
    for word, prons in EXTRA.items():
        d.setdefault(word, []).extend(tuple(p.split()) for p in prons)
    return d


@lru_cache(maxsize=1)
def prompts() -> dict[str, str]:
    out = {}
    for line in (PTDB / "DOCUMENTATION" / "TIMIT-PROMPTS.txt").read_text(encoding="latin-1").splitlines():
        if line.startswith(";"):
            continue
        m = re.match(r"\s*(.*\S)\s*\(((?:sa|si|sx)\d+)\)\s*$", line)
        if m:
            out[m.group(2)] = m.group(1)
    return out


def words(text: str) -> list[str]:
    """Lower-case dictionary words of a prompt; hyphenated words are split unless listed whole."""
    d = cmudict()
    out = []
    for token in re.split(r"[\s]+", text.lower()):
        token = token.strip("\"“”()[]{}:;,!?")
        if token in d and not token.endswith("."):
            out.append(token)
            continue
        token = token.strip("\"“”()[]{}:;,!?.").strip()
        if not token:
            continue
        if token in d:
            out.append(token)
            continue
        for part in re.split(r"[-/]+|--+", token):
            part = part.strip("\"“”()[]{}:;,!?.'") if part.strip("'") not in d and part not in d else part
            if part and part not in d and part.strip("'") in d:
                part = part.strip("'")
            if part:
                out.append(part)
    return out


def missing_words() -> dict[str, int]:
    d = cmudict()
    miss: dict[str, int] = {}
    for text in prompts().values():
        for w in words(text):
            if w not in d:
                miss[w] = miss.get(w, 0) + 1
    return miss


if __name__ == "__main__":
    p = prompts()
    m = missing_words()
    total = sum(len(words(t)) for t in p.values())
    print(f"{len(p)} prompts, {total} words, {len(m)} words not in the dictionary")
    print(" ".join(sorted(m)))
