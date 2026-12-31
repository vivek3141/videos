"""Check a BSD review against a fresh DOCX export of the Google recording tab.

    python bsd_sync.py recording.docx /path/to/BSD-Recut

Requires Python 3.10+ and FFmpeg. Run again with a fresh export after edits.
The recording script, private document URLs and rendered files stay off Git.
"""

import argparse
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

# Inclusive scene names for the excerpts in the review directory.
EXCERPTS = {
    "Opening": ("opening", "opening"),
    "Addition": ("chord", "chord"),
    "Directions": ("grid", "grid"),
    "Series-and-Zeros": ("analysis_plot", "analysis_plot"),
    "Proof": ("proof", "proof"),
}


def source_digest():
    root = Path(__file__).resolve().parent
    files = [root / "bsd.py", root / "bsd_sync.py"]
    files += sorted(p for p in (root / "bsd_film").iterdir()
                    if p.suffix in {".py", ".json", ".gp", ".csv"})
    return digest(json.dumps([(p.name, digest(p.read_bytes())) for p in files]).encode())


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


# Docs exports native subscripts and powers in their own Word runs. Use
# the equivalent single characters in plain-text captions so that neither
# the exponent nor the index disappears when the styling is removed.
SCRIPT_MAP = {
    "subscript": str.maketrans("0123456789pnmxkri+-", "₀₁₂₃₄₅₆₇₈₉ₚₙₘₓₖᵣᵢ₊₋"),
    "superscript": str.maketrans("0123456789nsr+-", "⁰¹²³⁴⁵⁶⁷⁸⁹ⁿˢʳ⁺⁻"),
}


def paragraph_value(para):
    pieces = []
    for run in para.findall(".//{*}r"):
        text = "".join(t.text or "" for t in run.findall(".//{*}t"))
        align = run.find("./{*}rPr/{*}vertAlign")
        if align is not None and text:
            role = next((v for k, v in align.attrib.items() if k.endswith("}val")), None)
            if role in SCRIPT_MAP:
                table = SCRIPT_MAP[role]
                require(all(ord(c) in table or c.isspace() for c in text),
                        f"Missing {role} equivalent in caption for {text!r}")
                text = text.translate(table)
        pieces.append(text)
    return "".join(pieces).strip()


def recording(docx):
    """The first three paragraphs are the title, byline and date. Skip section headings."""
    speech, layout, pictures = [], [], []
    with ZipFile(docx) as doc:
        rels = ElementTree.fromstring(doc.read("word/_rels/document.xml.rels"))
        targets = {r.get("Id"): r.get("Target") for r in rels}
        root = ElementTree.fromstring(doc.read("word/document.xml"))
        for para in root.findall(".//{*}p"):
            style = para.find("./{*}pPr/{*}pStyle")
            role = ""
            if style is not None:
                role = next(v for k, v in style.attrib.items() if k.endswith("}val"))
            text = paragraph_value(para)
            if text:
                layout.append((role, text))
                if len(layout) > 3 and not role.startswith("Heading"):
                    speech.extend(text.split())
            for image in para.findall(".//{*}blip"):
                rel = next(v for k, v in image.attrib.items() if k.endswith("}embed"))
                pictures.append((len(layout), digest(doc.read("word/" + targets[rel]))))
    require(layout and layout[0][0] == "Title" and speech, "Check recording tab structure")
    return speech, digest(json.dumps([layout, pictures]).encode()), len(pictures)


def ticks(timestamp):
    h, m, s, ms = map(int, re.split("[:,.]", timestamp))
    return ((h * 60 + m) * 60 + s) * 30 + (ms * 30 + 500) // 1000


def subtitles(srt):
    cues = []
    for block in re.split(r"\n\s*\n", srt.strip()):
        _, time, *lines = block.splitlines()
        a, b = map(ticks, time.split(" --> "))
        require((not cues or a >= cues[-1][1]) and a < b, f"Invalid cue {time}")
        cues.append((a, b, " ".join(" ".join(lines).split())))
    return cues


def verify(docx, folder):
    speech, signature, images = recording(docx)
    cues = subtitles((folder / "BSD-Review.srt").read_text())
    words = " ".join(c[2] for c in cues).split()
    if speech != words:
        n = next((i for i, pair in enumerate(zip(speech, words)) if pair[0] != pair[1]),
                 min(len(words), len(speech)))
        raise ValueError(f"Caption text differs from the recording script at word {n + 1}")

    embedded = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(folder / "BSD-Review.mp4"),
        "-map", "0:s:0", "-f", "srt", "-",
    ], text=True)
    require(subtitles(embedded) == cues, "Review has stale captions or times")
    with (folder / "scene-index.csv").open() as f:
        bounds = {r["Scene"]: (int(r["Review start tick"]), int(r["Review end tick (exclusive)"]))
                  for r in csv.DictReader(f)}
    for name, (first, last) in EXCERPTS.items():
        lo, hi = bounds[first][0], bounds[last][1]
        excerpt = subtitles((folder / f"BSD-{name}.srt").read_text())
        expected = [(a - lo, b - lo, t) for a, b, t in cues if lo <= a < hi]
        require(excerpt == expected and excerpt[-1][1] <= hi - lo, f"Stale {name} captions")

    release = json.loads((folder / "release.json").read_text())
    require(signature == release["document"], "Document text or illustrations have changed")
    require(source_digest() == release["source"], "Animation source changed")
    required = {"BSD-Production.zip", "BSD-Review.mp4", "BSD-Review.srt",
                "BSD-Reel.mp4", "scene-index.csv", "BSD-Script.docx", "BSD-Script.pdf"}
    required.update(f"BSD-{key}.{ext}" for key in EXCERPTS for ext in ("mp4", "srt"))
    require(required <= release["files"].keys(), "Missing entries in release manifest")
    for name, expected in release["files"].items():
        sha = hashlib.sha256()
        with (folder / name).open("rb") as data:
            for block in iter(lambda: data.read(1048576), b""):
                sha.update(block)
        require(sha.hexdigest() == expected, f"Changed export {name}")
    print(f"Verified {len(words)} words, {len(cues)} cues, {images} images and "
          f"{len(EXCERPTS)} excerpts for {release['commit'][:7]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording_docx", type=Path)
    parser.add_argument("review_directory", type=Path)
    args = parser.parse_args()
    verify(args.recording_docx, args.review_directory)
