"""Reproduce the published fix from the original 7.6 JAR. Requires a JDK and ASM 5.2."""
import argparse
import hashlib
import io
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
TILE = "com/sci/torcherino/blocks/tiles/TileTorcherino.class"
RESOURCES = [
    "mcmod.info",
    "assets/torcherino/recipes/compressed_torcherino.json",
    "assets/torcherino/recipes/double_compressed_torcherino.json",
]
OUTPUT = "torcherino-7.6-mc1.12.2-fix1.jar"


def verified(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise SystemExit(f"Unexpected SHA-256 for {path}. Check the version.")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("asm", type=Path)
    args = parser.parse_args()
    original = verified(args.original, "e4f6d6d26ddf794c4344aab0e95c8d3406e8b087699c79e330456a9aa4f897e5")
    asm = verified(args.asm, "254b82bec9da4f8efbc8b1f93ab2b87f7465227a82b36cf3d05d9e77a0e8dd2e")
    output = ROOT / "build" / OUTPUT
    if output.resolve() == args.original.resolve():
        raise SystemExit("Refusing to overwrite the input.")
    resources = ROOT / "src/main/resources"
    edits = {name: (resources / name).read_bytes() for name in RESOURCES}
    with zipfile.ZipFile(io.BytesIO(original)) as src, tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "asm.jar").write_bytes(asm)
        tile = work / "TileTorcherino.class"
        tile.write_bytes(src.read(TILE))
        subprocess.run(["javac", "-proc:none", "-cp", "asm.jar", "-d", ".",
                        str(ROOT / "tools/Patch.java")], cwd=work, check=True)
        subprocess.run(["java", "-cp", "." + os.pathsep + "asm.jar", "Patch"], cwd=work, check=True)
        edits[TILE] = tile.read_bytes()
        packed = io.BytesIO()
        with zipfile.ZipFile(packed, "w") as target:
            for entry in src.infolist():
                target.writestr(entry, edits.get(entry.filename, src.read(entry)))
    with zipfile.ZipFile(packed) as check, zipfile.ZipFile(ROOT / OUTPUT) as release:
        if check.testzip() or check.namelist() != release.namelist():
            raise SystemExit("Unexpected output archive structure")
        for name in check.namelist():
            if check.read(name) != release.read(name):
                raise SystemExit(f"Different from the published build: {name}")
    output.parent.mkdir(exist_ok=True)
    output.write_bytes(packed.getvalue())
    print(hashlib.sha256(packed.getvalue()).hexdigest(), output)


if __name__ == "__main__":
    main()
