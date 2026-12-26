# Gameplay animation format

Use `python game_animation.py plan examples/gameplay.json --out output/gameplay`.

The input is a JSON object with a required nonempty title and clips list, optional fps (integer 1–120, default 24), optional unique asset identifiers, and optional transitions.

A clip requires a unique `id`, nonempty `description` and positive `seconds` (up to one hour). Optional fields:
- `loop`: boolean, default false.
- `root_motion`: one of in_place, authored, unspecified (default).
- `assets`: unique string identifiers. Undeclared references produce warnings.
- `events`: objects with nonempty name and integer frame offset.
- `notes`: text.

Clip duration is rounded half-up to frames with a minimum of one frame. Each clip starts at frame 0, and its final frame is frame_count minus 1. This differs intentionally from the one-based sequential cinematic planner. Event offsets must be inside the clip and are sorted by offset and name. Duplicate event names at the same frame are rejected.

A transition requires `from`, `to` (both existing clip IDs), and nonempty `trigger`. Optional `blend_frames` is a nonnegative integer, defaults to 0, and describes an intended blend duration at the manifest fps. Duplicate origin/destination/trigger combinations are rejected.

The versioned `game-animation-manifest.json` is machine-readable planning metadata. Trigger and event names are plain data, not executable instructions. An importer must interpret them explicitly. The current implementation does not produce keyframes, blend poses, enforce gameplay state logic or implement engine-specific runtime import. See the [fictional gameplay example](../examples/gameplay.json).
