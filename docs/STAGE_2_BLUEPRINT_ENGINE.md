# Stage 2 — Production Blueprint Engine

## Purpose
The blueprint builder converts a structured JSON project brief into two deterministic planning artifacts:
- `production_blueprint.md`: readable character bible, world bible and timed storyboard.
- `storyboard.normalized.json`: normalized shot data for future Blender automation.

## Run in Colab
From the repository root:

```bash
python automation/blueprint_builder.py --input projects/sample_project.json --out-dir output/blueprint
```

## Expected checks
- Project title, premise and tone are present.
- Duration, FPS and resolution are valid.
- At least one character and one shot are supplied.
- Character names and shot IDs are unique.
- Shot times are valid, ordered and non-overlapping.
- First shot begins at 0 seconds and final shot ends at the project duration.
- Every shot contains action, camera, lighting, audio and continuity notes.

## Important limits
This is a planning-data validator and exporter, not an AI story generator. It does not create character meshes, rigs, environments, animation, narration audio or final video. Those capabilities will be added and tested in later stages. The existing benchmark notebook remains the rendering smoke test.
