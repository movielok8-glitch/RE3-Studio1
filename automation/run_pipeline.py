#!/usr/bin/env python3
"""One-command RE3 Studio pipeline for the current zero-budget prototype.

Runs planning, format selection, scene recipe, Blender preview, MP4 assembly,
technical checks and ZIP packaging. Storytelling currently uses an abstract
motion benchmark as a placeholder; it is NOT a character-led story render.
"""
import argparse, json, os, shutil, subprocess, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"

def run(cmd, label):
    print(f"\n[RUN] {label}", flush=True)
    subprocess.run([str(x) for x in cmd], cwd=ROOT, check=True)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--topic", required=True)
    p.add_argument("--project", default="projects/sample_project.json")
    p.add_argument("--blender", default="blender")
    args = p.parse_args()
    OUT.mkdir(exist_ok=True)
    project = ROOT / args.project
    selection = OUT / "selected_format.json"
    recipe = OUT / "scene_recipe.json"
    blueprint = OUT / "blueprint"
    frames = OUT / "production_frames"
    video = OUT / "re3_studio_preview.mp4"
    report = OUT / "pipeline_report.json"

    run([sys.executable, "automation/blueprint_builder.py", "--input", project, "--out-dir", blueprint], "Validate brief and build blueprint")
    run([sys.executable, "automation/format_selector.py", "--topic", args.topic, "--out", selection], "Select Shorts format")
    run([sys.executable, "automation/scene_recipe_builder.py", "--selection", selection, "--project", project, "--out", recipe], "Build timed scene recipe")

    selected = json.loads(selection.read_text(encoding="utf-8"))["selected_format"]
    if frames.exists():
        shutil.rmtree(frames)
    frames.mkdir(parents=True)

    if selected == "explainer":
        run([args.blender, "-b", "--python", "blender/recipe_scene_builder.py"], "Render explainer 3D blockout preview")
        source = OUT / "production_frames"
    else:
        run([args.blender, "-b", "--python", "blender/scene_builder.py"], "Render generic storytelling motion benchmark")
        source = OUT / "frames"
        report_note = "Storytelling format selected, but current render is an abstract motion benchmark, not a character-led story. Full storytelling scene generation remains unfinished."

    rendered = sorted(source.glob("frame_*.png"))
    if not rendered:
        raise RuntimeError(f"No rendered PNG frames found in {source}")
    if source != frames:
        for f in rendered:
            shutil.copy2(f, frames / f.name)

    fps = 24
    run([sys.executable, "editing/video_assembler.py", "--input", frames, "--output", video, "--fps", fps], "Assemble preview MP4")
    run([sys.executable, "automation/quality_checker.py", frames], "Validate rendered frames")
    run([sys.executable, "automation/quality_checker.py", video], "Validate MP4")

    data = {
        "topic": args.topic,
        "selected_format": selected,
        "frames": len(rendered),
        "fps": fps,
        "video": str(video.relative_to(ROOT)),
        "status": "technical_preview_created",
        "limitations": [
            "This is a procedural prototype, not a finished photorealistic short.",
            "No automatic voiceover, music, sound design or subtitles are generated.",
            "Storytelling currently renders an abstract motion benchmark, not a complete character-led story."
        ]
    }
    if selected == "storytelling":
        data["render_note"] = report_note
    report.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    zip_path = OUT / "RE3_Studio_Output.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for path in [video, report, selection, recipe]:
            z.write(path, path.relative_to(ROOT))
        for folder in [blueprint, frames]:
            for f in folder.rglob("*"):
                if f.is_file():
                    z.write(f, f.relative_to(ROOT))
    print("\n[PASS] RE3 pipeline completed")
    print("Video:", video)
    print("Report:", report)
    print("ZIP:", zip_path)
    print("Format:", selected)
    print("Frames:", len(rendered))

if __name__ == "__main__":
    try:
        main()
    except (subprocess.CalledProcessError, OSError, ValueError, RuntimeError) as exc:
        print(f"\n[FAIL] {exc}", file=sys.stderr)
        raise SystemExit(1)
