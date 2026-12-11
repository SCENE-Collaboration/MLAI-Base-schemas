# MLAI base tables for all DataJoint pipelines

The `base_schemas` folder is a python package that contains the definition of main schemas (ensemble of tables) that are shared across distinct pipelines. It comes in two flavours:

- `base_schemas.standalone`: the schemas `mice` and `exp`, as in v2. A mouse is identified by its `mouse_name`, a session by `(mouse_name, day, attempt)`.
- `base_schemas.scene_mlai`: the schema `mlai`, which extends the tables shared across labs in [SCENE-pipelines](https://github.com/SCENE-Collaboration/SCENE-pipelines). The mouse and the session are shared rows (`subject_id`, `session_id`); `mlai` adds what is specific to our lab.

```mermaid
flowchart LR
    subgraph standalone["base_schemas.standalone"]
        exp["exp: Session, Rig, Task, ..."] --> mice["mice: Mouse, Strain, Surgery, ..."]
    end
    subgraph scene_mlai["base_schemas.scene_mlai"]
        mlai["mlai: FacilityId, SessionInfo, Surgery, ..."]
    end
    subgraph shared["scene-pipelines (shared across labs)"]
        mouse["mouse: Mouse, Strain"] --> scene["scene: Subject, Session, Project, ..."]
    end
    mlai --> mouse
    mlai --> scene
```

Arrows are foreign keys. Both flavours can live in one database, and `base_schemas.scene_mlai.migrate_to_v001` copies standalone data into scene_mlai.

## Installation

### From source code

For the development version, clone the repository, and run

```
# for development
pip install -e ".[scene]"

# for usage: standalone only, or both flavours
pip install .
pip install ".[scene]"
```

Alternatively, the package can be directly installed using one of the following commands (`main` can be replaced by a commit hash or branch):

```
pip install "git+ssh://git@github.com/SCENE-Collaboration/MLAI-Base-schemas.git@main"
pip install "git+https://github.com/SCENE-Collaboration/MLAI-Base-schemas.git@main"
pip install "base-schemas[scene] @ git+https://github.com/SCENE-Collaboration/MLAI-Base-schemas.git@main"
```

The `[scene]` extra installs `scene-pipelines`, which `base_schemas.scene_mlai` needs.

### Building a distribution

To build an installable package (source release or wheel), run:

```
pip install build
python -m build .
```

which will create the release files in the `dist/` subfolder.
For example, for version "1.1.0", it will create:

```
dist
dist/base_schemas-1.1.0.tar.gz
dist/base_schemas-1.1.0-py3-none-any.whl
```

The wheel can be directly installed with pip:

```
pip install dist/base_schemas-1.1.0-py3-none-any.whl
```

This workflow is useful when e.g. distributing package versions for use within a Docker container.

## Usage

The schemas are not bound to the database on import: call `activate()`, or set `AUTO_ACTIVATE=1` to bind them on import.

``` python
import base_schemas.standalone
from base_schemas.standalone import mice, exp

base_schemas.standalone.activate()
print(mice.Mouse())
```

``` python
from scene_pipelines.core import SCENE_REGISTRY
from base_schemas.scene_mlai import mouse, session

SCENE_REGISTRY.activate_all()
print(mouse.FacilityId())
```

In scene_mlai, a new mouse or session is written with the helpers in `base_schemas.scene_mlai.ingestion`, which write the shared row and the lab row together. See [`examples/mlai_example.py`](examples/mlai_example.py).

The transfer GUI's metadata files are registered with `populate_base`: `base_schemas.standalone.populate_base`, or `base_schemas.scene_mlai.ingestion.populate_base` (which also takes the `project` of the sessions).

## Upgrading from v2

`from base_schemas.schemas import mice, exp` still works as before, with a deprecation warning. To move to the new path, import from `base_schemas.standalone` and bind as above. The tables and their database names are unchanged.

## Acknowledgments

We thank Prof. Mackenzie Mathis, Dr. Tanmay Nath, Dr. Gary Kane, and Dr. Mariia Popova for their early contributions to this codebase, which helped establish the foundation of the shared schemas used across pipelines.
