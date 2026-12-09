"""Inspect live TubeAPI /v1/images/generations and /v1/images/layers OpenAPI schemas."""
from __future__ import annotations

import json
import urllib.request

req = urllib.request.Request("https://tubeapi.io/v1/openapi.json", headers={"User-Agent": "Mozilla/5.0"})
spec = json.loads(urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "replace"))
for path, methods in sorted(spec.get("paths", {}).items()):
    if "image" in path.lower() or "layer" in path.lower():
        print("==>", path, list(methods.keys()))
        for m, obj in methods.items():
            if isinstance(obj, dict):
                print("  summary:", obj.get("summary"))
                rb = obj.get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema", {})
                if rb:
                    print("  request:", json.dumps(rb, indent=2)[:2200])
                resp = obj.get("responses", {}).get("200", {}).get("content", {}).get("application/json", {}).get("schema", {})
                if resp:
                    print("  response200:", json.dumps(resp, indent=2)[:1200])
