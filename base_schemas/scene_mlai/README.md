# MLAI base schemas on the SCENE layer (`mlai`)

The MLAI extension of the shared SCENE tables
([SCENE-pipelines](https://github.com/SCENE-Collaboration/SCENE-pipelines)).
The mouse and the session are shared rows (`Mouse`, `Session`, keyed by
`subject_id` / `session_id`); the `mlai` schema holds only what is specific to
MLAI, in tables that reference them. Needs the `[scene]` extra.

| File | Content |
|---|---|
| `_schema.py` | the `mlai` schema and its version |
| `mouse.py` | `FacilityId`, surgery, sacrifice, breeding, score sheets |
| `session.py` | `SessionInfo` and its lookups, `ExperimenterInfo`, `SessionScoreSheet` |
| `ingestion/` | write helpers (shared row and MLAI row in one transaction); `populate_base` for the cron job |
| `queries.py` | `mlai_mice`, `available_mice` |
| `migrate_to_v001.py` | copies the standalone `mice` / `exp` tables onto this layer |

Binding, usage and the worked example: see the [main README](../../README.md).
