#!/usr/bin/env python3
"""Validate a RE3 project brief and produce a deterministic production blueprint.

This module does not generate stories or 3D assets with AI. It validates planning
data supplied in JSON and exports a Markdown brief plus normalized shot list.
"""
import argparse
import json
import os
import sys


def require_text(obj, key, where):
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where}.{key} must be a non-empty string")
    return value.strip()


def validate_project(data):
    if not isinstance(data, dict):
        raise ValueError("Project file must contain a JSON object")

    project = {
        "title": require_text(data, "title", "project"),
        "premise": require_text(data, "premise", "project"),
        "tone": require_text(data, "tone", "project"),
    }
    duration = data.get("duration_seconds")
    fps = data.get("fps", 24)
    if not isinstance(duration, (int, float)) or duration <= 0:
        raise ValueError("duration_seconds must be a positive number")
    if not isinstance(fps, int) or fps < 1 or fps > 120:
        raise ValueError("fps must be an integer from 1 to 120")
    project["duration_seconds"] = float(duration)
    project["fps"] = fps

    resolution = data.get("resolution")
    if not isinstance(resolution, dict):
        raise ValueError("resolution must be an object with width and height")
    width, height = resolution.get("width"), resolution.get("height")
    if not all(isinstance(v, int) and v > 0 for v in (width, height)):
        raise ValueError("resolution width and height must be positive integers")
    project["resolution"] = {"width": width, "height": height}
    project["aspect_ratio"] = f"{width}:{height}"

    world = data.get("world")
    if not isinstance(world, dict):
        raise ValueError("world must be an object")
    project["world"] = {
        "location": require_text(world, "location", "world"),
        "layout": require_text(world, "layout", "world"),
        "palette": require_text(world, "palette", "world"),
        "continuity_rules": require_text(world, "continuity_rules", "world"),
    }

    characters = data.get("characters")
    if not isinstance(characters, list) or not characters:
        raise ValueError("characters must be a non-empty list")
    project["characters"] = []
    names = set()
    for index, character in enumerate(characters):
        where = f"characters[{index}]"
        if not isinstance(character, dict):
            raise ValueError(f"{where} must be an object")
        name = require_text(character, "name", where)
        if name.lower() in names:
            raise ValueError(f"duplicate character name: {name}")
        names.add(name.lower())
        project["characters"].append({
            "name": name,
            "role": require_text(character, "role", where),
            "visual_identity": require_text(character, "visual_identity", where),
            "immutable_features": require_text(character, "immutable_features", where),
        })

    shots = data.get("shots")
    if not isinstance(shots, list) or not shots:
        raise ValueError("shots must be a non-empty list")
    normalized = []
    seen_ids = set()
    previous_end = 0.0
    for index, shot in enumerate(shots):
        where = f"shots[{index}]"
        if not isinstance(shot, dict):
            raise ValueError(f"{where} must be an object")
        shot_id = require_text(shot, "id", where)
        if shot_id in seen_ids:
            raise ValueError(f"duplicate shot id: {shot_id}")
        seen_ids.add(shot_id)
        start, end = shot.get("start"), shot.get("end")
        if not isinstance(start, (int, float)) or not isinstance(end, (int, float)):
            raise ValueError(f"{where}.start and .end must be numbers in seconds")
        if start < 0 or end <= start or end > duration:
            raise ValueError(f"{where} has an invalid time range")
        if start < previous_end:
            raise ValueError(f"{where} overlaps the previous shot")
        normalized.append({
            "id": shot_id,
            "start": float(start),
            "end": float(end),
            "beat": require_text(shot, "beat", where),
            "action": require_text(shot, "action", where),
            "camera": require_text(shot, "camera", where),
            "lighting": require_text(shot, "lighting", where),
            "audio": require_text(shot, "audio", where),
            "continuity": require_text(shot, "continuity", where),
        })
        previous_end = float(end)

    if normalized[0]["start"] != 0:
        raise ValueError("The first shot must start at 0 seconds")
    if normalized[-1]["end"] != float(duration):
        raise ValueError("The final shot must end at duration_seconds")

    project["shots"] = normalized
    project["estimated_frames"] = round(project["duration_seconds"] * fps)
    return project


def render_markdown(project):
    lines = [
        f"# Production Blueprint — {project['title']}", "",
        f"**Premise:** {project['premise']}", "",
        f"**Tone:** {project['tone']}", "",
        f"**Duration:** {project['duration_seconds']:g}s | **FPS:** {project['fps']} | "
        f"**Resolution:** {project['resolution']['width']}×{project['resolution']['height']} "
        f"({project['aspect_ratio']})", "",
        "## Character Bible",
    ]
    for character in project["characters"]:
        lines += [
            f"### {character['name']}",
            f"- Role: {character['role']}",
            f"- Visual identity: {character['visual_identity']}",
            f"- Immutable features: {character['immutable_features']}", "",
        ]
    world = project["world"]
    lines += [
        "## World Bible",
        f"- Location: {world['location']}",
        f"- Layout: {world['layout']}",
        f"- Palette: {world['palette']}",
        f"- Continuity rules: {world['continuity_rules']}", "",
        "## Timed Storyboard",
        "| Shot | Time | Beat | Action | Camera | Lighting | Audio | Continuity |",
        "|---|---:|---|---|---|---|---|---|",
    ]
    for shot in project["shots"]:
        lines.append(
            f"| {shot['id']} | {shot['start']:g}–{shot['end']:g}s | {shot['beat']} | "
            f"{shot['action']} | {shot['camera']} | {shot['lighting']} | "
            f"{shot['audio']} | {shot['continuity']} |"
        )
    lines += ["", "## Technical Estimate",
              f"- Estimated frames: {project['estimated_frames']}",
              "- Status: planning data validated; 3D asset generation and animation are not performed by this tool.",
              ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Build and validate a RE3 production blueprint.")
    parser.add_argument("--input", default="projects/sample_project.json")
    parser.add_argument("--out-dir", default="output/blueprint")
    args = parser.parse_args()

    try:
        with open(args.input, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        project = validate_project(data)
        os.makedirs(args.out_dir, exist_ok=True)
        json_path = os.path.join(args.out_dir, "storyboard.normalized.json")
        md_path = os.path.join(args.out_dir, "production_blueprint.md")
        with open(json_path, "w", encoding="utf-8") as handle:
            json.dump(project, handle, indent=2, ensure_ascii=False)
        with open(md_path, "w", encoding="utf-8") as handle:
            handle.write(render_markdown(project))
        print("PASS: project brief validated")
        print(f"Shots: {len(project['shots'])}")
        print(f"Estimated frames: {project['estimated_frames']}")
        print(f"Blueprint: {md_path}")
        print(f"Normalized storyboard: {json_path}")
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
