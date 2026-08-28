"""Adapter for the NeuroGhost registry meta-model.

Fetches and parses the LinkML schema from:
https://github.com/sensein/NeuroGhost/blob/main/meta_model.yaml
"""
from __future__ import annotations

import urllib.error
import urllib.request

import yaml

META_MODEL_URL = (
    "https://raw.githubusercontent.com/sensein/NeuroGhost/main/meta_model.yaml"
)


def load_meta_model(url: str = META_MODEL_URL, timeout: int = 30) -> dict:
    """Fetch and parse the NeuroGhost meta-model YAML from GitHub."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return yaml.safe_load(resp.read())
    except urllib.error.URLError as exc:
        raise RuntimeError(
            f"Could not fetch NeuroGhost meta-model from {url}: {exc}"
        ) from exc


class NeuroGhostMetaModel:
    """Parsed wrapper around the NeuroGhost registry meta-model schema."""

    def __init__(self, raw: dict) -> None:
        self._raw = raw

    @classmethod
    def fetch(cls, url: str = META_MODEL_URL, timeout: int = 30) -> "NeuroGhostMetaModel":
        """Fetch the live meta-model from NeuroGhost's GitHub repository."""
        return cls(load_meta_model(url, timeout))

    @property
    def name(self) -> str:
        return self._raw.get("name", "")

    @property
    def classes(self) -> dict:
        return self._raw.get("classes", {})

    @property
    def slots(self) -> dict:
        return self._raw.get("slots", {})

    @property
    def enums(self) -> dict:
        return self._raw.get("enums", {})

    def class_names(self) -> list[str]:
        return list(self.classes.keys())

    def slot_names(self) -> list[str]:
        return list(self.slots.keys())

    def raw(self) -> dict:
        return dict(self._raw)

    def __repr__(self) -> str:
        return (
            f"NeuroGhostMetaModel(name={self.name!r}, "
            f"classes={len(self.classes)}, slots={len(self.slots)}, "
            f"enums={len(self.enums)})"
        )
