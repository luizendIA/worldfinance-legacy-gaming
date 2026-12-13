"""Produz uma faixa pt-BR com falas traduzidas e tempos em segundos."""
from pathlib import Path
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from array import array
from decimal import Decimal

BASE = Path(__file__).resolve().parent
RATE = 22050

def stamp(ms):
    seconds, fraction = divmod(ms, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{fraction:03}"

def read_rows(source):
    if source.suffix.lower() == ".srt":
        def seconds(t):
            h,m,s = t.replace(",", ".").split(":")
            return int(h)*3600 + int(m)*60 + Decimal(s)
        rows = []
        for block in re.split(r"\n[ \t]*\n+", source.read_text(encoding="utf-8-sig").strip()):
            lines = block.splitlines()
            if lines and lines[0].isdigit():
                lines.pop(0)
            a,b = lines[0].split("-->")
            text = re.sub(r"<[^>]*>", "", " ".join(lines[1:])).strip()
            voice = "Maria"
            match = re.match(r"^(Maria|Daniel):\s*", text)
            if match:
                voice, text = match[1], text[match.end():]
            rows.append(dict(inicio=seconds(a.strip()), fim=seconds(b.strip()), voz=voice, pt_br=text))
        return rows
    if source.suffix.lower() != ".csv":
        raise ValueError("Use CSV ou SRT em português.")
    with source.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def render(source):
    rows = read_rows(source)
    if not rows:
        raise ValueError("Roteiro vazio")
    target = BASE / (source.stem + "-pt-BR")
    with tempfile.TemporaryDirectory(dir=BASE) as temp:
        work = Path(temp)
        plan, times, subtitles = [], [], []
        previous = 0
        for i, row in enumerate(rows, 1):
            start, end = [int(Decimal(row[k])*1000) for k in ("inicio", "fim")]
            text = row["pt_br"].strip()
            if start < previous or end <= start or end > 7200000 or not text or row["voz"] not in ("Maria", "Daniel"):
                raise ValueError(f"Confira tradução, tempo e voz na fala {i}")
            previous = end
            times.append((start, end))
            plan.append(dict(voice=row["voz"], text=text, path=str(work / f"{i:04}.wav")))
            subtitles.append(f"{i}\n{stamp(start)} --> {stamp(end)}\n{text}\n\n")
        spec = work / "plan.json"
        spec.write_text(json.dumps(plan), encoding="utf-8")
        shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        subprocess.run([str(shell), "-NoProfile", "-File", str(BASE / "Vozes.ps1"), str(spec)], check=True)
        with wave.open(str(work / "mix.wav"), "wb") as out:
            out.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
            for cue, (start, end) in zip(plan, times):
                with wave.open(cue["path"], "rb") as src:
                    if (src.getnchannels(), src.getsampwidth(), src.getframerate()) != (1,2,RATE):
                        raise ValueError(f"Formato inesperado: {src.getparams()}")
                    frames = src.readframes(src.getnframes())
                    if not frames or max(map(abs, array("h", frames))) < 100:
                        raise ValueError("Áudio vazio")
                    if src.getnframes() > end*RATE//1000 - start*RATE//1000:
                        raise ValueError(f"Fala muito longa em {stamp(start)}. Encurte a tradução.")
                    print(cue["voice"], stamp(start), round(src.getnframes()/RATE, 2), "s")
                    while out.tell() < start*RATE//1000:
                        out.writeframesraw(bytes(2*min(RATE,start*RATE//1000-out.tell())))
                    out.writeframes(frames)
            while out.tell() < previous*RATE//1000:
                out.writeframesraw(bytes(2*min(RATE,previous*RATE//1000-out.tell())))
        (work / "mix.srt").write_text("".join(subtitles), encoding="utf-8-sig")
        target.mkdir(exist_ok=True)
        for item in [*work.glob("*.wav"), work / "mix.srt"]:
            with tempfile.NamedTemporaryFile(dir=target, delete=False) as dest:
                with item.open("rb") as src:
                    shutil.copyfileobj(src, dest)
            Path(dest.name).replace(target / item.name)
        print(target)

if __name__ == "__main__":
    render(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else BASE / "demo.csv")
