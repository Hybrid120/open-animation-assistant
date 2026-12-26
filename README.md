# Open Animation Assistant

A local-first, open-source production assistant for independent animation and small creative teams.

The initial release helps turn a scene brief into a structured shot plan, continuity checklist, production checklist and Blender timeline setup. It is not an animation or video generation model. Its purpose is to make the work surrounding animation easier to organize and iterate.

## Quick start

Requires Python 3.10+; no additional packages or API keys needed.

```sh
python assistant.py plan examples/scene.json --out output
python -m unittest discover -s tests -v
```

Outputs:

- `shot-list.csv`: shots in sequence with frame ranges and camera notes.
- `production-plan.md`: storyboard notes, asset requirements, lighting and continuity checks.
- `assistant-brief.md`: a review prompt for an AI assistant of your choice; review it before sharing externally.
- `setup_blender.py`: a Blender script that creates timeline markers and shot cameras in the current scene, without changing existing objects. Review changes or use a new scene first.

To use Blender: open a new project, switch to the Scripting workspace, open the generated `setup_blender.py`, and choose Run Script. Blender is optional; the planner itself is tested without Blender.

## Design principles

- **Original work first:** support original stylized animation and hybrid 2D/3D production without recreating third-party characters, films or assets.
- **Creator-controlled data:** projects, prompts and source assets stay local unless a creator explicitly chooses to share them.
- **Portable planning:** readable JSON, Markdown, CSV and a Blender script, rather than a proprietary file format.
- **Small-team friendly:** a practical starting point for independent creators.

## What works now

- Scene and shot validation; duration-to-frame conversion.
- A sequential shot list with camera metadata and optional beats.
- Reusable asset identifiers, continuity review, and production task generation.
- AI review brief generation without automatic API calls.
- Blender timeline/camera setup script generation.

## Development roadmap

See [the roadmap](docs/ROADMAP.md) for proposed features including storyboard previews, rig and pose assist, character and shot consistency, stylized rendering support, and opt-in model integrations. These are plans, not shipped features.

See [input format](docs/SCENE_FORMAT.md), [privacy](docs/PRIVACY.md), and [contribution guidelines](CONTRIBUTING.md).

## Project status

Early, experimental prototype. No adoption metrics, production deployment, or affiliation with any animation studio or AI provider are claimed. Feedback, bug reports and contributions are welcome.

## License

Source code and documentation are provided under the [MIT License](LICENSE). Private projects, imported assets and third-party dependencies are not relicensed by this repository.
