#!/usr/bin/env python3
"""Triage Anki note exports for long answers and isolated vocabulary notes.

Input is a JSON array of notes_info records or an object with a ``notes`` array.
This is a shortlist, not an automatic decision to rewrite a card.
"""

import argparse
import html
import json
import re
from pathlib import Path


SOUND = re.compile(r"\[sound:[^\]]+\]")
TAGS = re.compile(r"<[^>]*>")
INLINE_TAG = re.compile(r"</?(?:mark|b|i|u|span|em|strong)\b", re.I)
WORDS = re.compile(r"[^\W_]+(?:[-’'][^\W_]+)*", re.UNICODE)


def plain(value: str) -> str:
    without_sound = SOUND.sub("", value)
    without_tags = TAGS.sub(
        lambda match: "" if INLINE_TAG.match(match.group()) else " ",
        without_sound,
    )
    return " ".join(html.unescape(without_tags).split())


def word_count(value: str) -> int:
    return len(WORDS.findall(plain(value)))


def field(note: dict, name: str) -> str:
    item = note.get("fields", {}).get(name, "")
    return item.get("value", "") if isinstance(item, dict) else item


def audit(notes: list[dict], minimum_words: int, target_model: str) -> dict:
    long_answers = []
    isolated_words = []
    for note in notes:
        model = note.get("modelName", "")
        answer = plain(field(note, "Answer"))
        if model == target_model and word_count(answer) >= minimum_words:
            long_answers.append({
                "id": note.get("noteId"), "words": word_count(answer),
                "prompt": plain(field(note, "Prompt")), "answer": answer,
                "audio": bool(field(note, "Audio")),
            })
        if model != target_model:
            front = plain(field(note, "Front"))
            back = plain(field(note, "Back"))
            if 0 < word_count(front) <= 3 and 0 < word_count(back) <= 3:
                isolated_words.append({
                    "id": note.get("noteId"), "model": model,
                    "front": front, "back": back,
                    "has_word_audio": bool(SOUND.search(field(note, "Front"))),
                    "cards": note.get("cards", []),
                })
    long_answers.sort(key=lambda item: (-item["words"], item["id"]))
    isolated_words.sort(key=lambda item: item["id"])
    return {"total": len(notes), "long_answers": long_answers,
            "isolated_words": isolated_words}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes_json", type=Path)
    parser.add_argument("--min-words", type=int, default=7)
    parser.add_argument("--target-model", default="Deutsch · Sprechen")
    args = parser.parse_args()
    loaded = json.loads(args.notes_json.read_text(encoding="utf-8"))
    notes = loaded["notes"] if isinstance(loaded, dict) else loaded
    print(json.dumps(audit(notes, args.min_words, args.target_model),
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
