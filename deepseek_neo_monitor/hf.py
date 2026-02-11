from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ACTIVITY_URL = "https://huggingface.co/organizations/deepseek-ai/activity/all"
ORG_PREFIX = "deepseek-ai/"


@dataclass(frozen=True)
class PublishedModelEvent:
    model_id: str  # e.g. "DeepSeek-OCR-2"
    actor: str | None  # e.g. "HaoranWei"
    when_text: str | None  # e.g. "15 days ago"

    @property
    def full_id(self) -> str:
        return f"{ORG_PREFIX}{self.model_id}"

    @property
    def model_url(self) -> str:
        return f"https://huggingface.co/{self.full_id}"

    def to_dict(self) -> dict[str, Any]:
        return {**asdict(self), "full_id": self.full_id, "url": self.model_url}


def now_iso_local() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def agent_browser_cmd_prefix() -> list[str]:
    """
    Windows notes:
    - `agent-browser` might be a `.cmd` shim (from npm). Python can't CreateProcess that reliably,
      so run via `cmd.exe /c`.
    - If it's `.ps1`, run via `pwsh -File`.
    """
    override = os.environ.get("AGENT_BROWSER_PATH")
    if override:
        return [override]

    which = shutil.which("agent-browser")
    if which:
        lower = which.lower()
        if lower.endswith(".exe"):
            return [which]
        if lower.endswith((".cmd", ".bat")):
            return ["cmd.exe", "/c", which]
        if lower.endswith(".ps1"):
            return ["pwsh", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", which]

    appdata = os.environ.get("APPDATA")
    if appdata:
        ps1 = Path(appdata) / "npm" / "agent-browser.ps1"
        if ps1.exists():
            return ["pwsh", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1)]

    return ["agent-browser"]


def run_agent_browser(session: str, *args: str, timeout_s: int = 120) -> str:
    cmd = agent_browser_cmd_prefix() + ["--session", session, *args]
    proc = subprocess.run(
        cmd,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        timeout=timeout_s,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            "agent-browser failed",
            {"cmd": cmd, "code": proc.returncode, "stdout": (proc.stdout or "")[-2000:], "stderr": (proc.stderr or "")[-2000:]},
        )
    return proc.stdout or ""


def best_effort_close(session: str) -> None:
    try:
        subprocess.run(
            agent_browser_cmd_prefix() + ["--session", session, "close"],
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            timeout=30,
        )
    except Exception:
        pass


def normalize_ws(text: str) -> str:
    return " ".join(text.split())


def extract_published_model_events(body_text: str) -> list[PublishedModelEvent]:
    norm = normalize_ws(body_text)

    if "deepseek-ai's activity" not in norm and "deepseek-ai’s activity" not in norm:
        raise ValueError("activity page text did not look like deepseek-ai activity feed")

    events: list[PublishedModelEvent] = []
    for m in re.finditer(r"\bpublished a model\b", norm, flags=re.IGNORECASE):
        after = norm[m.end() : m.end() + 260]
        model_m = re.search(r"\bdeepseek-ai/([A-Za-z0-9][A-Za-z0-9_.-]{1,120})\b", after)
        if not model_m:
            continue
        model_id = model_m.group(1)

        before = norm[max(0, m.start() - 120) : m.start()]
        actor_m = re.search(r"([A-Za-z0-9][A-Za-z0-9_.-]{1,80})\s*$", before)
        actor = actor_m.group(1) if actor_m else None

        when_m = re.search(
            r"(\d+\s+(?:minutes?|hours?|days?)\s+ago|about\s+\d+\s+months?\s+ago|[A-Z][a-z]{2,8}\s+\d{1,2},\s+\d{4})",
            after,
        )
        when_text = when_m.group(1) if when_m else None

        events.append(PublishedModelEvent(model_id=model_id, actor=actor, when_text=when_text))

    seen: set[str] = set()
    dedup: list[PublishedModelEvent] = []
    for ev in events:
        if ev.model_id in seen:
            continue
        seen.add(ev.model_id)
        dedup.append(ev)
    return dedup


def head_ok(url: str, timeout_s: int = 20) -> tuple[bool, int | None, str | None]:
    try:
        req = Request(url, method="HEAD", headers={"User-Agent": "deepseek-neo-monitor/0.1.0"})
        with urlopen(req, timeout=timeout_s) as resp:
            code = getattr(resp, "status", None) or resp.getcode()
            return (200 <= int(code) < 400, int(code), None)
    except HTTPError as e:
        return (False, int(e.code), f"HTTP {e.code}")
    except URLError as e:
        return (False, None, str(e.reason))
    except Exception as e:
        return (False, None, str(e))


def load_state(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"seen_published_models": [], "last_check_at": None}
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(path: Path, state: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def check_activity_feed(
    *,
    state_path: Path,
    url: str = ACTIVITY_URL,
    session: str,
) -> tuple[int, dict[str, Any]]:
    """
    Returns (exit_code, payload).
    Exit codes:
      0: OK, no new models (or bootstrap baseline initialized)
      1: error (payload contains error)
      2: new models detected
    """
    checked_at = now_iso_local()
    bootstrap = not state_path.exists()

    try:
        run_agent_browser(session, "open", url, timeout_s=120)
        run_agent_browser(session, "wait", "--load", "networkidle", timeout_s=120)
        body_text = run_agent_browser(session, "get", "text", "body", timeout_s=120)

        events = extract_published_model_events(body_text)
        if not events:
            raise ValueError("no published-model events found; refusing to update state")

        state = load_state(state_path)
        seen_models = set(state.get("seen_published_models", []))

        if bootstrap and not seen_models:
            state["last_check_at"] = checked_at
            state["seen_published_models"] = sorted({ev.model_id for ev in events})
            save_state(state_path, state)
            payload: dict[str, Any] = {
                "checked_at": checked_at,
                "source_url": url,
                "published_events": [ev.to_dict() for ev in events[:10]],
                "new_published_models": [],
                "rejected_candidates": [],
                "note": "bootstrap baseline initialized; no alert emitted",
            }
            return 0, payload

        new_events = [ev for ev in events if ev.model_id not in seen_models]

        validated_new: list[dict[str, Any]] = []
        rejected: list[dict[str, Any]] = []
        for ev in new_events:
            ok, code, reason = head_ok(ev.model_url)
            if ok:
                validated_new.append({**ev.to_dict(), "validation": {"status": "ok", "http": code}})
                continue
            if code in (401, 403):
                validated_new.append({**ev.to_dict(), "validation": {"status": "restricted", "http": code, "reason": reason}})
                continue
            rejected.append({**ev.to_dict(), "http": code, "reason": reason})

        payload = {
            "checked_at": checked_at,
            "source_url": url,
            "published_events": [ev.to_dict() for ev in events[:10]],
            "new_published_models": validated_new,
            "rejected_candidates": rejected,
        }

        state["last_check_at"] = checked_at
        if validated_new:
            state["seen_published_models"] = sorted(seen_models.union({ev["model_id"] for ev in validated_new}))
        save_state(state_path, state)

        return (2 if validated_new else 0), payload

    except Exception as e:
        payload = {"checked_at": checked_at, "source_url": url, "error": str(e)}
        return 1, payload

