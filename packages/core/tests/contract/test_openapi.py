"""The portfolio consumes this API. Any schema change must be deliberate:

UPDATE_SNAPSHOT=1 uv run pytest packages/core/tests/contract
"""

import json
import os
from pathlib import Path

from farol.api.app import create_app

SNAPSHOT = Path(__file__).parent / "openapi.snapshot.json"


def test_openapi_matches_snapshot():
    current = create_app(with_lifespan=False).openapi()
    if os.environ.get("UPDATE_SNAPSHOT") or not SNAPSHOT.exists():
        SNAPSHOT.write_text(json.dumps(current, indent=2, sort_keys=True) + "\n")
    assert current == json.loads(SNAPSHOT.read_text()), "API contract changed; update the snapshot"
