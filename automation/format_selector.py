#!/usr/bin/env python3
"""Choose an initial RE3 Shorts format from a topic.

This is a transparent, offline keyword heuristic, not an AI semantic model.
It can be replaced by a model-backed classifier later without changing the
JSON output contract.
"""
import argparse
import json
import re

EXPLAINER_TERMS = {
    "why", "how", "what happens", "how does", "why do", "why does",
    "science", "body", "brain", "heart", "blood", "space", "planet",
    "animal", "animals", "ocean", "underwater", "airplane", "plane",
    "machine", "device", "object", "technology", "trick", "fact", "facts",
    "kyun", "kaise", "kya hota", "kaise hota", "kyu", "kyon",
    "science", "insaan ka", "sharir", "dimaag", "dil", "hawai jahaz",
    "jahaz", "machine", "device", "raaz", "secret", "reason",
}
STORY_TERMS = {
    "story", "tale", "student", "boy", "girl", "man", "woman", "person",
    "family", "brother", "sister", "friend", "king", "queen", "village",
    "school", "taxi", "driver", "stranger", "one day", "once", "suddenly",
    "ek din", "ek ladka", "ek ladki", "aadmi", "aurat", "parivar",
    "bhai", "behen", "dost", "raja", "rani", "gaon", "school",
    "driver", "ajnabi", "achanak", "kahani", "incident",
}

def score(topic, terms):
    normalized = re.sub(r"[^a-z0-9\\s]", " ", topic.lower())
    normalized = re.sub(r"\\s+", " ", normalized).strip()
    return sum(2 if " " in term and term in normalized else 1
               for term in terms if (term in normalized if " " in term
                                     else re.search(r"\\b" + re.escape(term) + r"\\b", normalized)))

def select_format(topic):
    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("topic must be a non-empty string")
    explainer = score(topic, EXPLAINER_TERMS)
    storytelling = score(topic, STORY_TERMS)
    if explainer > storytelling:
        selected = "explainer"
        reason = "The topic contains more how/why, fact, object, or science cues."
    elif storytelling > explainer:
        selected = "storytelling"
        reason = "The topic contains more character, event, or narrative cues."
    else:
        selected = "explainer"
        reason = ("The keyword scores are tied; explainer is the default. "
                  "A semantic AI classifier can improve ambiguous decisions later.")
    total = explainer + storytelling
    confidence = "low" if explainer == storytelling or total <= 1 else "medium"
    return {
        "topic": topic.strip(),
        "selected_format": selected,
        "scores": {"explainer": explainer, "storytelling": storytelling},
        "confidence": confidence,
        "reason": reason,
        "classifier": "offline_keyword_heuristic",
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", required=True, help="Shorts topic or premise")
    parser.add_argument("--out", help="Optional JSON output path")
    args = parser.parse_args()
    result = select_format(args.topic)
    rendered = json.dumps(result, indent=2, ensure_ascii=False)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(rendered + "\\n")
    print(rendered)

if __name__ == "__main__":
    main()
