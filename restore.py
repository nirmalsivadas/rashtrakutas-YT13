"""Restore the large source files in a fresh checkout. Python 3.9 or later."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
parts = root / "source-parts"
manifest = json.loads((parts / "manifest.json").read_text("utf8"))
for relative, record in manifest.items():
    target = (root / relative).resolve()
    if not target.is_relative_to(root):
        raise ValueError(relative)
    if target.exists():
        if hashlib.sha256(target.read_bytes()).hexdigest() != record["sha256"]:
            raise SystemExit(f"Preserved modified file {relative}. Move it aside to restore the original.")
        print("Verified", relative)
        continue
    data = b"".join((parts / segment).read_bytes() for segment in record["parts"])
    if hashlib.sha256(data).hexdigest() != record["sha256"]:
        raise SystemExit(f"Missing or corrupt source data for {relative}")
    target.parent.mkdir(exist_ok=True, parents=True)
    with target.open("xb") as out:
        out.write(data)
    print("Restored", relative)
