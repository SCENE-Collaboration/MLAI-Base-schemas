# MLAI base schemas

DataJoint tables for the mice and sessions of the M-lab of Adaptive Intelligence
(MLAI), shared by the lab's pipelines. They come in two flavours: standalone,
or on top of the SCENE layer shared across labs
([SCENE-pipelines](https://github.com/SCENE-Collaboration/SCENE-pipelines)).
Both are supported and can live in one database.

## The two flavours

```mermaid
flowchart BT
    subgraph standalone["standalone: base_schemas.standalone"]
        exp["<b>exp</b><br/>Session (mouse_name, day, attempt)<br/>Rig, Task, Experimenter, ..."]
        mice["<b>mice</b><br/>Mouse (mouse_name)<br/>Strain, Surgery, score sheets, ..."]
        exp --> mice
    end
    subgraph scene_mlai["scene_mlai: base_schemas.scene_mlai"]
        mlai["<b>mlai</b><br/>FacilityId, SessionInfo,<br/>Surgery, score sheets, ..."]
    end
    subgraph shared["SCENE layer: scene-pipelines, shared across labs"]
        mouse["<b>mouse</b><br/>Mouse, Strain"]
        scene["<b>scene</b><br/>Lab, Project, Subject (subject_id),<br/>Session (session_id)"]
        mouse --> scene
    end
    mlai --> mouse
    mlai --> scene
    mice -. migrate_to_v001 .-> mlai
```

Boxes are database schemas; arrows are foreign keys (the dashed one copies data).

| | standalone | scene_mlai |
|---|---|---|
| Package | `base_schemas.standalone` | `base_schemas.scene_mlai` |
| Install | `base-schemas` | `base-schemas[scene]` |
| Database schemas | `mice`, `exp` | `mlai`, on the shared `scene` and `mouse` |
| A mouse is keyed by | `mouse_name` | `subject_id` (UUID, shared layer) |
| A session is keyed by | `(mouse_name, day, attempt)` | `session_id` (UUID, shared layer) |
| Referenced by | e.g. VR4Mice, FreelyMoving NP | pipelines on the SCENE layer, e.g. MouseAR |

In scene_mlai, the mouse and the session themselves are shared rows; the `mlai`
schema holds only what is specific to MLAI. Details:
[`standalone`](base_schemas/standalone/README.md),
[`scene_mlai`](base_schemas/scene_mlai/README.md).

## Installation

Python 3.10 or later.

```
pip install "base-schemas @ git+https://github.com/SCENE-Collaboration/MLAI-Base-schemas.git@dev"          # standalone
pip install "base-schemas[scene] @ git+https://github.com/SCENE-Collaboration/MLAI-Base-schemas.git@dev"   # both flavours
pip install -e ".[scene]"                                                                                 # development
```

`dev` can be replaced by a tag, commit or branch. The `scene` extra installs `scene-pipelines`.

## Binding to the database

Importing a module defines its tables but does not connect to the database.
Configure the connection (`DJ_HOST`, `DJ_USER`, `DJ_PASS`), then bind:

```python
# standalone: {DJ_SCHEMA_PREFIX}mice and {DJ_SCHEMA_PREFIX}exp
import base_schemas.standalone

base_schemas.standalone.activate()

# scene_mlai: {DJ_SCHEMA_PREFIX}mlai and the shared schemas it references
from scene_pipelines.core import SCENE_REGISTRY

import base_schemas.scene_mlai.session

SCENE_REGISTRY.activate_all()
```

Or set `AUTO_ACTIVATE=1`: importing a module then binds its schema, in both flavours.

## Usage: standalone

```python
from base_schemas.standalone import exp, mice

sessions = exp.Session & {"mouse_name": "Tick"}
```

The transfer GUI's metadata files are registered by the cron job:

```python
from base_schemas.standalone.populate_base import populate_base

populate_base("/data/mice_metadata", suppress_errors=True)
```

## Usage: scene_mlai

Write through the helpers, not with `insert1`: the shared row and the MLAI row
go in one transaction, and the shared row gets a provenance stamp.
`SCENE_DEPLOYMENT_ID` must be set (see the SCENE-pipelines README). `Lab` and
`Project` rows are written once by an admin (`scene_pipelines.ingestion.scene.admin`).

```python
from datetime import date

from base_schemas.scene_mlai.ingestion import (
    ensure_mlai_experimenter,
    populate_base,
    register_mlai_mouse,
    register_mlai_session,
)

ensure_mlai_experimenter("E01", "jdoe")  # the code is shared; the name stays in mlai
register_mlai_mouse("Tick", "F", mouse_id=1042, date_of_birth=date(2025, 11, 3))
register_mlai_session(
    "Tick",
    date(2026, 2, 11),
    1,
    project={"project_name": "mousear"},
    experimenter_name="jdoe",
    rig_id=1,
    task_name="AR_visual_discrimination",
)

# cron job: as in standalone, plus the project of the pipeline
populate_base("/data/mice_metadata", project={"project_name": "mousear"}, suppress_errors=True)
```

Queries across the layers: `base_schemas.scene_mlai.queries` (`mlai_mice`,
`available_mice`). Worked example of the whole flavour:
[`examples/mlai_example.py`](examples/mlai_example.py).

## Copying standalone data onto the SCENE layer

`base_schemas.scene_mlai.migrate_to_v001` copies the `mice` / `exp` rows into
scene_mlai through the same helpers as new data. It leaves the standalone tables
untouched, and every step can be re-run. Bind both flavours first. Two maps are
decided by hand once: what each standalone `strain` value means on the shared
layer (strain and genotype), and the shared code of each experimenter. See
section 7 of the example.

## Upgrading

**From v2.** Nothing breaks. The tables and their database names are
unchanged, and the v2 import paths `base_schemas.schemas.mice` / `exp` and
`base_schemas.scripts.populate_base` still work: they bind on import as in v2
(`USE_LAZY_SCHEMA=1` to skip) and raise a deprecation warning. They will be
removed in a later major version. To move to the new paths:

1. Import from `base_schemas.standalone` instead of `base_schemas.schemas`
   (and `base_schemas.standalone.populate_base` instead of
   `base_schemas.scripts.populate_base`).
2. Bind: v2 bound the schemas on import, the new paths do not. Set
   `AUTO_ACTIVATE=1`, or call `base_schemas.standalone.activate()`.

**From 3.0.0rc.** `base_schemas.legacy` is now `base_schemas.standalone`
(`migrate_to_v001` moved to `base_schemas.scene_mlai`), and
`base_schemas.schemas.mouse` / `session`, `base_schemas.ingestion` and
`base_schemas.queries` are now under `base_schemas.scene_mlai`.

## Other tools

`base_schemas.scripts.sync.sync_tables` copies rows between two database
servers, for tables of either flavour.

## Tests

```
pytest tests/test_populate_base_helpers.py tests/test_sync.py   # no database, standalone only
pytest tests/test_mlai_populate.py                              # no database, needs [scene]
pytest tests/                                                   # with DJ_HOST, DJ_USER, DJ_PASS
```

## Acknowledgments

We thank Prof. Mackenzie Mathis, Dr. Tanmay Nath, Dr. Gary Kane, and Dr. Mariia Popova for their early contributions to this codebase, which helped establish the foundation of the shared schemas used across pipelines.
