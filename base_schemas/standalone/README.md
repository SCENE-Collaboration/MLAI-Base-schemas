# MLAI base schemas, standalone (`mice` / `exp`)

The MLAI tables without the SCENE layer: a mouse is keyed by `mouse_name`, a
session by `(mouse_name, day, attempt)`. Downstream pipelines (e.g. VR4Mice,
FreelyMoving NP) reference `mice.Mouse` and `exp.Session`. The table definitions
are those of v2.0.0. Needs no `scene-pipelines`.

| File | Content |
|---|---|
| `mice.py` | `Mouse`, `Strain`, surgery, sacrifice, breeding, mouse score sheets |
| `exp.py` | `Session` and its lookups (rig, task, experimenter, ...), `SessionScoreSheet` |
| `populate_base.py` | registers the transfer GUI's metadata files (cron job) |

The schemas are not bound on import. Bind them with

```python
import base_schemas.standalone

base_schemas.standalone.activate()  # {DJ_SCHEMA_PREFIX}mice, {DJ_SCHEMA_PREFIX}exp
```

or set `AUTO_ACTIVATE=1` to bind them on import.

The v2 paths `base_schemas.schemas.mice` / `exp` still work (deprecated). Upgrading
from v2 and copying these tables onto the SCENE layer: see the
[main README](../../README.md).
