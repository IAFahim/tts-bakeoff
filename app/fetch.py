import json
import sys

from huggingface_hub import snapshot_download

CONFIG = json.load(open("/lab/app/models.json"))
model = next(entry for entry in CONFIG["models"] + CONFIG["listeners"] if entry["id"] == sys.argv[1])
for part in model.get("fetch", []):
    snapshot_download(part["repo"], revision=part["revision"], local_dir=f"/lab/models/{part['dir']}",
                      allow_patterns=part.get("allow"), ignore_patterns=part.get("ignore"), token=True if part.get("gated") else False)
    print("fetched", part["repo"], part["revision"][:10])
