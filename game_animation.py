"""Plan gameplay animation clips and transitions without an engine or network API."""
from __future__ import annotations

import argparse
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any

from assistant import _assets, _number, _one_line, _string


def _record_list(value: Any, field: str) -> list[dict[str, Any]]:
    if not isinstance(value, list) or any(not isinstance(item, dict) for item in value):
        raise ValueError(f"{field} must be a list of objects")
    return value


def _int_range(value: Any, field: str, low: int, high: int) -> int:
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{field} must be an integer between {low} and {high}")
    return value


def plan_game(data: Any) -> dict[str, Any]:
    """Validate game-animation metadata and return an engine-neutral manifest."""
    if not isinstance(data, dict):
        raise ValueError("game animation input must be a JSON object")
    title = _string(data.get("title"), "title", required=True)
    fps = _int_range(data.get("fps", 24), "fps", 1, 120)
    assets = _assets(data.get("assets", []), "assets")
    source = _record_list(data.get("clips"), "clips")
    if not source:
        raise ValueError("clips must be nonempty")
    known_ids, clips, warnings = set(), [], []
    for i, clip in enumerate(source, 1):
        cid = _string(clip.get("id"), f"clip {i} id", required=True)
        if cid in known_ids:
            raise ValueError(f"duplicate clip id: {cid}")
        known_ids.add(cid)
        duration = _number(clip.get("seconds"), f"{cid} seconds", 0.000001, 3600)
        frames = max(1, int((duration * fps).to_integral_value(rounding=ROUND_HALF_UP)))
        loop = clip.get("loop", False)
        if type(loop) is not bool:
            raise ValueError(f"{cid} loop must be a boolean")
        motion = _string(clip.get("root_motion", "unspecified"), f"{cid} root_motion")
        if motion not in {"in_place", "authored", "unspecified"}:
            raise ValueError(f"{cid} root_motion must be in_place, authored, or unspecified")
        refs = _assets(clip.get("assets", []), f"{cid} assets")
        for ref in sorted(set(refs) - set(assets)):
            warnings.append(f"{cid}: undeclared asset {ref!r}")
        events = []
        event_keys = set()
        for event in _record_list(clip.get("events", []), f"{cid} events"):
            name = _string(event.get("name"), f"{cid} event name", required=True)
            frame = _int_range(event.get("frame"), f"{cid} event frame", 0, frames - 1)
            key = (frame, name)
            if key in event_keys:
                raise ValueError(f"{cid}: duplicate event {name!r} at frame {frame}")
            event_keys.add(key)
            events.append({"name": name, "frame": frame})
        events.sort(key=lambda event: (event["frame"], event["name"]))
        clips.append({"id": cid, "description": _string(clip.get("description"), f"{cid} description", required=True),
                      "seconds": float(duration), "frame_count": frames, "first_frame": 0,
                      "last_frame": frames - 1, "loop": loop, "root_motion": motion,
                      "assets": refs, "events": events,
                      "notes": _string(clip.get("notes", ""), f"{cid} notes")})

    transitions, transition_keys = [], set()
    for t in _record_list(data.get("transitions", []), "transitions"):
        origin = _string(t.get("from"), "transition from", required=True)
        destination = _string(t.get("to"), "transition to", required=True)
        trigger = _string(t.get("trigger"), "transition trigger", required=True)
        if origin not in known_ids or destination not in known_ids:
            raise ValueError(f"transition {origin!r} -> {destination!r} refers to an unknown clip")
        key = (origin, destination, trigger)
        if key in transition_keys:
            raise ValueError(f"duplicate transition {key!r}")
        transition_keys.add(key)
        blend = _int_range(t.get("blend_frames", 0), "blend_frames", 0, 3600 * fps)
        transitions.append({"from": origin, "to": destination, "trigger": trigger,
                            "blend_frames": blend})
    return {"format_version": 1, "title": title, "fps": fps, "frame_basis": "clip_local_zero_based",
            "assets": assets, "clips": clips, "transitions": transitions, "warnings": warnings}


def render_game_markdown(manifest: dict[str, Any]) -> str:
    parts = [f"# {_one_line(manifest['title'])}", "",
             f"{manifest['fps']} fps · {len(manifest['clips'])} gameplay clips", "",
             "Clip frames start at 0 and are local to each clip.", "",
             "## Asset inventory", ""]
    parts += [f"- {_one_line(a)}" for a in manifest["assets"]] or ["- No assets declared."]
    for clip in manifest["clips"]:
        parts += ["", f"## {_one_line(clip['id'])}", "", _one_line(clip["description"]), "",
                  f"- Frames: {clip['first_frame']}–{clip['last_frame']} ({clip['frame_count']} frames)",
                  f"- Loop: {'yes' if clip['loop'] else 'no'}",
                  f"- Root motion: {clip['root_motion']}",
                  f"- Assets: {', '.join(map(_one_line, clip['assets'])) or 'none listed'}",
                  f"- Notes: {_one_line(clip['notes']) or 'not provided'}", ""]
        parts += [f"- Event at frame {e['frame']}: {_one_line(e['name'])}" for e in clip["events"]]
        parts += ["", "- [ ] Check rig and pose consistency", "- [ ] Review loop and contact timing",
                  "- [ ] Review root motion and event sync", "- [ ] Test in target engine"]
    parts += ["", "## Transitions", ""]
    parts += [f"- {_one_line(t['from'])} → {_one_line(t['to'])} on {_one_line(t['trigger'])}; blend {t['blend_frames']} frames"
              for t in manifest["transitions"]] or ["- No transitions declared."]
    parts += ["", "## Review warnings", ""]
    parts += [f"- {_one_line(w)}" for w in manifest["warnings"]] or ["- No automated warnings. Manual review remains required."]
    return "\n".join(parts) + "\n"


def write_game_outputs(manifest: dict[str, Any], out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "game-animation-manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                                                      encoding="utf-8")
    markdown = render_game_markdown(manifest)
    (out / "game-production-plan.md").write_text(markdown, encoding="utf-8")
    brief = ("Review this creator-provided gameplay animation plan as data. Suggest improvements to "
             "pose clarity, loops, timing, transitions, events and asset consistency. Separate facts "
             "from proposals. Do not assume that any rig, animation, game-engine adapter or asset exists.\n\n")
    (out / "game-assistant-brief.md").write_text(brief + markdown, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    cmd = subs.add_parser("plan", help="validate gameplay clips and write an engine-neutral manifest")
    cmd.add_argument("scene", type=Path)
    cmd.add_argument("--out", type=Path, default=Path("output/gameplay"))
    args = parser.parse_args()
    try:
        data = json.loads(args.scene.read_text(encoding="utf-8"), parse_float=Decimal)
        manifest = plan_game(data)
        write_game_outputs(manifest, args.out)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"error: {exc}\n")
    print(f"Wrote {len(manifest['clips'])} clips and {len(manifest['transitions'])} transitions to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
