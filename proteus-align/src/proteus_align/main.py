"""Proteus — global entry-point object for the alignment pipeline.

Typical usage::

    from proteus_align import Proteus
    from proteus_align.adapters.mock_registry import YamlRegistry

    registry = YamlRegistry([Path("schema_a.yaml"), Path("schema_b.yaml")])
    proteus = Proteus(registry=registry)
    mapping_set = proteus.align("schema_a", "schema_b")

To also pull in the live NeuroGhost meta-model::

    proteus = Proteus.with_neuroghost(registry=registry)
    print(proteus.meta_model)           # NeuroGhostMetaModel(...)
"""
from __future__ import annotations

from .interfaces import EmbeddingBackend, ReasonerBackend, RegistryAdapter
from .models import MappingSet
from . import pipeline


class Proteus:
    """Single gateway to the PROTEUS alignment pipeline.

    Wraps the registry adapter, optional backends, and optional meta-model
    into one object so callers never touch individual stage modules directly.
    """

    def __init__(
        self,
        registry: RegistryAdapter,
        embedder: EmbeddingBackend | None = None,
        reasoner: ReasonerBackend | None = None,
        meta_model=None,
    ) -> None:
        self.registry = registry
        self.embedder = embedder
        self.reasoner = reasoner
        self.meta_model = meta_model

    @classmethod
    def with_neuroghost(
        cls,
        registry: RegistryAdapter,
        embedder: EmbeddingBackend | None = None,
        reasoner: ReasonerBackend | None = None,
        timeout: int = 30,
    ) -> "Proteus":
        """Build a Proteus instance with the NeuroGhost meta-model fetched live.

        Raises RuntimeError if the network call fails.
        """
        from .adapters.neuroghost import NeuroGhostMetaModel

        meta_model = NeuroGhostMetaModel.fetch(timeout=timeout)
        return cls(
            registry=registry,
            embedder=embedder,
            reasoner=reasoner,
            meta_model=meta_model,
        )

    def align(self, subject_schema: str, object_schema: str) -> MappingSet:
        """Run the full alignment pipeline and return a proposed MappingSet."""
        return pipeline.run(
            self.registry,
            subject_schema,
            object_schema,
            embedder=self.embedder,
            reasoner=self.reasoner,
        )

    def __repr__(self) -> str:
        return (
            f"Proteus(registry={self.registry!r}, "
            f"embedder={self.embedder!r}, "
            f"reasoner={self.reasoner!r}, "
            f"meta_model={self.meta_model!r})"
        )
