# proteus-align

Alignment computation for the PROTEUS schema registry. Proposes SSSOM mappings
between registered schemas via a staged pipeline (lexical blocking → signal
scoring → predicate assignment → coherence repair).

## Install

```bash
# pip
pip install -e ".[dev]"

# uv
uv pip install -e ".[dev]"
```

Requirements: Python ≥ 3.11, PyYAML (no other runtime deps).

## Quick start

```python
from pathlib import Path
from proteus_align import Proteus
from proteus_align.adapters.mock_registry import YamlRegistry

registry = YamlRegistry([Path("schema_a.yaml"), Path("schema_b.yaml")])
proteus = Proteus(registry=registry)

ids = registry.schema_ids()
mapping_set = proteus.align(ids[0], ids[1])

print(f"{len(mapping_set.mappings)} proposed mappings")
print(f"{len(mapping_set.vetoes)} vetoed pairs")
```

### With the NeuroGhost meta-model

`Proteus.with_neuroghost()` fetches the live
[NeuroGhost meta-model](https://github.com/sensein/NeuroGhost/blob/main/meta_model.yaml)
and attaches it to the instance (requires network access):

```python
proteus = Proteus.with_neuroghost(registry=registry)
print(proteus.meta_model)
# NeuroGhostMetaModel(name='schema_registry_meta_model', classes=14, slots=69, enums=4)

print(proteus.meta_model.class_names())
# ['RegistryEntity', 'RegistryClass', 'RegistryProperty', ...]
```

The meta-model adapter can also be used standalone:

```python
from proteus_align.adapters.neuroghost import NeuroGhostMetaModel

mm = NeuroGhostMetaModel.fetch()
print(mm.classes["RegistryProperty"])
```

## CLI

```bash
# via entry-point (after install)
proteus-align schema_a.yaml schema_b.yaml out.sssom.tsv

# via module
python -m proteus_align schema_a.yaml schema_b.yaml out.sssom.tsv

# run against the bundled test fixtures
python -m proteus_align tests/fixtures/schema_a.yaml tests/fixtures/schema_b.yaml out.sssom.tsv
```

Writes `out.sssom.tsv` (proposed mappings) and `out.vetoes.tsv` (hard-vetoed
pairs, useful as a data-quality audit).

## Architecture

```
main.py               Proteus — global entry-point object
pipeline.py           orchestrator; the only module that imports all stages
interfaces.py         Protocols: RegistryAdapter, EmbeddingBackend, ReasonerBackend
models.py             frozen dataclasses; no stage logic
units.py              QUDT dimension vectors + unit veto

stage0_profiles.py    MatchingProfile assembly
stage1_blocking.py    high-recall candidate generation + unit veto
stage2_signals.py     per-pair signal vector (7 signals)
stage3_calibration.py signal combination → calibrated confidence
stage4_predicate.py   graded predicate assignment (exact/close/broad/narrow/related)
stage5_repair.py      global coherence repair
stage6_write.py       SSSOM TSV output, review_status=PROPOSED

adapters/
  mock_registry.py    YamlRegistry — loads schema YAML files (for tests/dev)
  neuroghost.py       NeuroGhostMetaModel — fetches live meta-model from NeuroGhost
  noop_reasoner.py    IdentityOnlyReasoner — no-op reasoner for tests
```

Pluggable backends (embedder, reasoner) are passed into `Proteus` and flow
through to the pipeline — stage modules never import concrete backends directly.

## Plugging in your own registry

Implement the `RegistryAdapter` protocol from `proteus_align.interfaces`:

```python
from proteus_align.interfaces import RegistryAdapter
from proteus_align.models import MatchingProfile

class MyRegistryAdapter:
    def schema_ids(self) -> list[str]: ...
    def elements(self, schema_id: str) -> list[MatchingProfile]: ...

proteus = Proteus(registry=MyRegistryAdapter())
```

## Development

```bash
pip install -e ".[dev]"
pytest                    # must pass before any commit
```

See `CLAUDE.md` for architecture invariants and `docs/IMPLEMENTATION_PLAN.md`
for milestone status (M1 implemented, M2–M5 stubbed).
