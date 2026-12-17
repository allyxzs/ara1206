import json, sys
from pathlib import Path
from . import __version__
from .core import DEMO, diagnose, grafico_svg
from .web import serve

def main(argv=None):
    args = [a for a in (argv if argv is not None else sys.argv[1:])]
    cleaned = []
    skip = False
    for a in args:
        if skip: skip = False; continue
        if a == "--lang": skip = True; continue
        cleaned.append(a)
    cmd = cleaned[0] if cleaned else "demo"
    if cmd in ("--version", "version"):
        print(f"ara1206 {__version__}")
    elif cmd == "demo":
        print(json.dumps({"input": DEMO, **diagnose(DEMO)}, indent=2, ensure_ascii=False))
    elif cmd == "diagnose":
        if len(cleaned) < 2:
            print("usage: ara1206 diagnose <queues.json>", file=sys.stderr); return 2
        data = json.loads(Path(cleaned[1]).read_text(encoding="utf-8"))
        print(json.dumps(diagnose(data), indent=2, ensure_ascii=False))
    elif cmd == "grafico":
        if len(cleaned) > 1: Path(cleaned[1]).write_text(grafico_svg(), encoding="utf-8")
        else: sys.stdout.write(grafico_svg())
    elif cmd == "serve":
        serve()
    else:
        print(f"unknown command: {cmd}", file=sys.stderr); return 2
    return 0
