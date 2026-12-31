"""Download the pinned model revisions into $VIENEU_HOME/hf, point refs/main at them
(so offline lookups resolve to exactly the audited files) and write models.lock.json
with a sha256 per file. Usage: python fetch_models.py [--qa]"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

common.setup_env(online=True)
from huggingface_hub import snapshot_download  # noqa: E402

PINS = json.loads((Path(__file__).resolve().parent / "models.pin.json").read_text())


def main():
    tiers = ["core"] + (["qa"] if "--qa" in sys.argv else [])
    lock = json.loads(common.LOCK_FILE.read_text()) if common.LOCK_FILE.exists() else {"repos": {}}
    hub = Path(os.environ["HF_HOME"]) / "hub"
    for tier in tiers:
        for repo, pin in PINS[tier].items():
            rev = pin["revision"]
            have = lock["repos"].get(repo, {})
            if have.get("revision") == rev and all((hub / f"models--{repo.replace('/', '--')}" / "snapshots" / rev / f).exists()
                                                   for f in have.get("files", {})) and have.get("files"):
                print(f"✓ {repo}@{rev[:12]} already present")
                continue
            print(f"↓ {repo}@{rev[:12]}")
            path = Path(snapshot_download(repo, revision=rev, allow_patterns=pin["files"]))
            ref = hub / f"models--{repo.replace('/', '--')}" / "refs" / "main"
            ref.parent.mkdir(parents=True, exist_ok=True)
            ref.write_text(rev)          # offline "main" == the pinned, audited revision
            files = {}
            for f in sorted(path.rglob("*")):
                if f.is_file():
                    files[str(f.relative_to(path))] = common.sha256_file(f)
            lic = (path / "README.md").read_text(encoding="utf-8", errors="ignore") if (path / "README.md").exists() else ""
            found = "license: " + pin["license"] in lic.split("---")[1] if lic.startswith("---") else None
            if found is False:
                sys.exit(f"✗ {repo}: model card licence is not {pin['license']} any more — stop and re-check before use")
            lock["repos"][repo] = {"revision": rev, "license": pin["license"], "license_verified": bool(found),
                                   "tier": tier, "files": files}
            size = sum(f.stat().st_size for f in path.rglob("*") if f.is_file())
            print(f"  {len(files)} files, {size / 1e6:.0f} MB, licence {pin['license']}")
    common.VIENEU_HOME.mkdir(parents=True, exist_ok=True)
    common.write_json(common.LOCK_FILE, lock)
    print(f"✓ wrote {common.LOCK_FILE}")


if __name__ == "__main__":
    main()
