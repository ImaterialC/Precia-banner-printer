"""Resolve display names from the local TL glossary and voice cast translations."""

import json
from pathlib import Path


def pickup_names(checkout: Path, unit_id: int, base_id: int, actor_jp: str) -> tuple[str, str]:
    glossary = checkout / "docs/glossary"
    manifest = json.loads((glossary / "manifest.json").read_text(encoding="utf-8-sig"))
    if manifest["schema_version"] != 4:
        raise ValueError("Home Pickup requires Canonical Glossary v4.")

    def domain(key: str):
        path = glossary / manifest["files"][key]
        return json.loads(path.read_text(encoding="utf-8-sig"))

    references = domain("units")["references"]
    character_id = references.get(str(unit_id), references.get(str(base_id)))
    entries = [row for row in domain("characters") if row["id"] == character_id]
    if len(entries) != 1 or not entries[0].get("en"):
        raise ValueError(f"Missing or ambiguous character for unit {unit_id} in glossary v4.")
    name = entries[0]["en"].strip()

    # The glossary voice object contains dialogue guidance. Cast translations live in TL text.
    text = checkout / "src/BepInEx/Translation/en/Text"
    for relative in ("0_MasterDB/VoiceActors.txt", "Character/2_Voice Actress.txt"):
        path = text / relative
        if not path.is_file():
            continue
        actors = set()
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            key, sep, value = line.partition("=")
            if sep and key.strip() == actor_jp and value.strip():
                actors.add(value.strip())
        if len(actors) > 1:
            raise ValueError(f"Conflicting cast translations for {name} in {path}.")
        if actors:
            return name, actors.pop()
    raise ValueError(f"No English cast translation for {name} in TL voice actor files.")
