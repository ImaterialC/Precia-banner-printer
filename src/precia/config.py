"""Configuration loading for Precia Banner Printer."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PreciaConfig:
    priconnere_tl_root: Path
    kyouka_root: Path
    workspace_dir: Path
    templates_dir: Path
    output_dir: Path
    truth_version_file: Path
    gacha_banner_subdir: str
    general_banner_subdir: str

    @classmethod
    def from_file(cls, path: Path) -> PreciaConfig:
        raw = json.loads(path.read_text(encoding="utf-8"))
        paths = raw["paths"]
        state = raw["state"]
        deploy = raw["deployment"]
        return cls(
            priconnere_tl_root=Path(paths["priconnere_tl_root"]),
            kyouka_root=Path(paths["kyouka_root"]),
            workspace_dir=Path(paths["workspace_dir"]),
            templates_dir=Path(paths["templates_dir"]),
            output_dir=Path(paths["output_dir"]),
            truth_version_file=Path(state["truth_version_file"]),
            gacha_banner_subdir=str(deploy["gacha_banner_subdir"]),
            general_banner_subdir=str(deploy["general_banner_subdir"]),
        )
