from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from deepseek_neo_monitor import hf


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON only")
    parser.add_argument("--state", default=str(Path("data") / "state.json"))
    parser.add_argument("--url", default=hf.ACTIVITY_URL)
    args = parser.parse_args(argv)

    session = f"dsmon-{os.getpid()}-{int(datetime.now(tz=timezone.utc).timestamp())}"
    state_path = Path(args.state)

    try:
        code, payload = hf.check_activity_feed(state_path=state_path, url=args.url, session=session)
        if args.json:
            sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
        else:
            if code == 2 and payload.get("new_published_models"):
                for ev in payload["new_published_models"]:
                    sys.stdout.write(f"NEW MODEL: {ev['full_id']} ({ev.get('when_text') or 'time unknown'})\n")
            elif code == 0:
                sys.stdout.write("No new published models.\n")
            else:
                sys.stderr.write(f"ERROR: {payload.get('error','unknown')}\n")
        return code
    finally:
        hf.best_effort_close(session)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
