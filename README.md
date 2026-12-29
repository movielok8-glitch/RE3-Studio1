# RE3 Studio
Phone-controlled, zero-budget-first automated 3D animation production system.

## MVP
RE3 Studio builds short, original 3D animation benchmarks with Blender Python, reusable scene assets, visual-realism helpers and automated technical checks.

### Important limits
- Free cloud GPU/CPU availability is limited and not guaranteed.
- Android is the control device; full Blender rendering should run on a compatible remote/cloud computer.
- This core scaffold does not include a paid AI API or promise automatic text-to-3D generation.
- The first milestone is a procedural 10-second test scene, then expand after it works.

## One-command Colab pipeline
Open the [RE3 Studio Colab notebook](https://colab.research.google.com/github/movielok8-glitch/RE3-Studio1/blob/main/notebooks/RE3_Studio_Colab.ipynb), run the cells from top to bottom, and change the `TOPIC` value in the master-run cell. The pipeline creates a preview MP4, a technical report and a ZIP package.

Current limitation: the explainer path renders a simple procedural aircraft-lavatory blockout. The storytelling path currently renders an abstract motion benchmark, not a finished character-led story. Automatic voiceover, full character rigging and photoreal assets are not implemented yet.

## Quick start
Install Blender 4.x and FFmpeg on a compatible machine. Run:
```bash
blender -b -P blender/scene_builder.py
python editing/video_assembler.py --input output/frames --output output/re3_demo.mp4 --fps 24
python automation/quality_checker.py output/re3_demo.mp4
```
See [SKILL.md](SKILL.md) for the production rules, [SETUP.md](SETUP.md) for phone-first setup, and [Stage 2 Blueprint Engine](docs/STAGE_2_BLUEPRINT_ENGINE.md) for the structured planning workflow.

## Modules
- agents/: production role instructions
- automation/format_selector.py: selects explainer or storytelling format from a topic using a transparent offline keyword heuristic\n- automation/blueprint_builder.py: validates project briefs and exports a normalized timed storyboard
- re3_visual_engine/: materials, lighting, atmosphere and colour helpers
- blender/: procedural scene builder
- automation/: runner and quality checks
- editing/: MP4 assembly
- templates/: project, character, world and storyboard templates

MIT license for original project code. Third-party assets keep their own licences.
