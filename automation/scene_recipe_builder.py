#!/usr/bin/env python3
"""Turn a selected Shorts format and project brief into a scene recipe.

This is a deterministic planning bridge for the Blender scene engine. It does
not create meshes, characters, materials, animation, narration, or final video.
"""
import argparse
import json
import os


def build_recipe(selection, project):
    fmt = selection.get("selected_format")
    if fmt not in {"explainer", "storytelling"}:
        raise ValueError("selected_format must be 'explainer' or 'storytelling'")
    shots = project.get("shots")
    if not isinstance(shots, list) or not shots:
        raise ValueError("project must contain a non-empty shots list")

    recipe_shots = []
    for index, shot in enumerate(shots, 1):
        if fmt == "explainer":
            visual_mode = "object_or_process_demonstration"
            coverage = ["establishing_view", "subject_close_up", "detail_insert"]
            priority = "Make the object, mechanism, or process visually understandable."
        else:
            visual_mode = "character_action_and_story_beat"
            coverage = ["character_establishing", "action_medium_shot", "reaction_or_payoff"]
            priority = "Keep character identity, screen direction, and story action continuous."

        recipe_shots.append({
            "shot_id": shot.get("id", f"S{index:02d}"),
            "start_seconds": shot["start"],
            "end_seconds": shot["end"],
            "story_beat": shot["beat"],
            "visual_mode": visual_mode,
            "action_brief": shot["action"],
            "camera_brief": shot["camera"],
            "lighting_brief": shot["lighting"],
            "coverage_suggestions": coverage,
            "visual_priority": priority,
            "continuity": shot["continuity"],
            "audio_brief": shot["audio"],
        })

    return {
        "project_title": project["title"],
        "topic": selection["topic"],
        "selected_format": fmt,
        "selection_confidence": selection.get("confidence", "unknown"),
        "production_style": "original stylized-realistic cinematic 3D",
        "duration_seconds": project["duration_seconds"],
        "fps": project.get("fps", 24),
        "resolution": project["resolution"],
        "characters": project.get("characters", []),
        "world": project.get("world", {}),
        "shots": recipe_shots,
        "generation_status": {
            "recipe": "created",
            "3d_meshes": "not_created",
            "character_rigging": "not_created",
            "animation": "not_created",
            "voiceover": "not_created",
            "final_video": "not_created",
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selection", required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    with open(args.selection, encoding="utf-8") as f:
        selection = json.load(f)
    with open(args.project, encoding="utf-8") as f:
        project = json.load(f)

    result = build_recipe(selection, project)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("PASS: format-specific scene recipe created")
    print("Format:", result["selected_format"])
    print("Shots:", len(result["shots"]))
    print("Recipe:", args.out)
    print("Note: this is a scene plan; Blender assets and animation are not generated yet.")


if __name__ == "__main__":
    main()
