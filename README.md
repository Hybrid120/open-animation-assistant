# Open Animation Assistant

A local-first, open-source production toolkit for independent **video game development and animated filmmaking**.

A small creative team often needs both real-time gameplay animation and authored cinematic storytelling. The project aims to make these workflows interoperable: plan character and prop requirements once, organize gameplay animation clips and cinematic shots, and reuse production metadata without exposing private creative projects.

The current prototype organizes animation production, generates local AI review briefs, validates timing, and exports portable planning artifacts. It is not an animation generation model or a game engine.

## Two connected workflows

| Animated filmmaking and game cinematics | Interactive game animation |
| --- | --- |
| Storyboard and shot planning | Gameplay clip and state planning |
| Shot duration and continuous frame ranges | Loop flags and clip-local frame ranges |
| Camera, lighting and continuity notes | Root-motion intent and timed events |
| Blender preview timeline/camera script | Validated clip transitions and blend timing |
| Production checklist and AI review brief | Engine-neutral JSON manifest and review checklist |

Shared foundations include original asset identifiers, clear timing conventions, human review and local-first project data.

## Quick start

Requires Python 3.10+; no additional packages or API keys needed.

```sh
# Film scenes and video game cutscenes
python assistant.py plan examples/scene.json --out output/cinematics

# Real-time gameplay animation planning
python game_animation.py plan examples/gameplay.json --out output/gameplay

python -m unittest discover -s tests -v
```

### Cinematic outputs

- `shot-list.csv`: sequential shots, inclusive timeline frame ranges and camera notes.
- `production-plan.md`: storyboarding, assets, lighting, continuity and review checks.
- `assistant-brief.md`: prompt for a creator-chosen AI assistant; inspect before sharing.
- `setup_blender.py`: generates timeline markers and preview shot cameras in a Blender scene. Use a new scene and review its settings before running.

To use the script, open a new Blender project and run it in the Scripting workspace. Blender is optional; its runtime has not yet been tested in this prototype.

### Gameplay outputs

- `game-animation-manifest.json`: engine-neutral clip metadata, loop flags, root-motion intent, clip-relative events and state-transition metadata.
- `game-production-plan.md`: gameplay animation review tasks for loops, rigs, contact timing, transitions and engine testing.
- `game-assistant-brief.md`: local AI review prompt for the gameplay plan.

The manifest is a planning and handoff format. It does not generate animations, automatically build an animation state machine, or import itself into a game engine.

## Project principles

- Original game and film assets; no recreations of third-party creative works.
- Creator-controlled data: no network requests or silent project uploads.
- Portable JSON, CSV, Markdown and Blender script outputs.
- A single modular toolkit for independent creators working across interactive and linear media.

## Roadmap

See [the development roadmap](docs/ROADMAP.md) for planned features, including rig and pose-assistance adapters, game engine interchange, facial animation, storyboard previews, character consistency and original stylized 2D/3D rendering workflows.

For input details, see [cinematic scene format](docs/SCENE_FORMAT.md) and [game animation format](docs/GAME_ANIMATION_FORMAT.md). See [privacy](docs/PRIVACY.md) and [contribution guidelines](CONTRIBUTING.md).

## Project status

Early experimental prototype. No established adoption metrics, production deployments, or studio or AI-provider affiliation are claimed. Feedback, reproducible bug reports and contributions are welcome.

## License

Software and documentation are provided under the [MIT License](LICENSE). Private projects, imported assets and third-party dependencies are not relicensed by this repository.
