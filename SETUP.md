# Phone-first setup

1. Open this repository in GitHub from your Android phone.
2. Keep source code, prompts and configuration in GitHub; do not commit rendered MP4s or large binary assets.
3. Run Blender on a compatible remote computer or a permitted notebook session. Free compute is quota-limited and may stop unexpectedly.
4. For a notebook, start it manually from the provider's official UI; do not turn a free notebook into a persistent public server or bypass provider limits.
5. Save render outputs to storage you control before the session ends.
6. Start with the 10-second procedural scene. Only increase duration/resolution after the first MP4 passes checks.

## Requirements
- Blender 4.x
- Python 3.10+ for helper scripts (Blender uses its bundled Python)
- FFmpeg/ffprobe for video assembly and inspection

## Run
```bash
blender -b -P blender/scene_builder.py
python editing/video_assembler.py --input output/frames --output output/re3_demo.mp4 --fps 24
python automation/quality_checker.py output/re3_demo.mp4
```

No cloud provider is guaranteed to provide free GPU access. Do not put API keys in repository files.
