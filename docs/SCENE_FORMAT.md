# Scene input

A scene is a JSON object. See [the example](../examples/scene.json).

| Field | Type | Notes |
| --- | --- | --- |
| title | string | Required; scene title. |
| fps | integer | Optional, default 24; 1–120. |
| assets | list of strings | Optional, unique reusable asset identifiers. |
| shots | list | Required and nonempty. |

Each shot has a unique `id`, positive `seconds`, nonempty `description`, and optional `framing`, `camera`, `lighting`, `beat`, `assets`, `continuity` and `lens_mm` fields. The optional text fields default to an empty string; assets defaults to an empty list; lens defaults to 50mm. Lens may be 10–300mm.

The tool converts duration to frames by decimal half-up rounding, with a minimum of one frame per shot. Frames are inclusive, begin at frame 1 and place each next shot after the preceding shot. Undeclared asset references trigger a review warning. Scene names and notes are treated as data, not executable commands.

The initial Blender output adds timeline markers and preview cameras at a generic default position; it does not animate characters, infer finished camera transforms, or render the scene.
