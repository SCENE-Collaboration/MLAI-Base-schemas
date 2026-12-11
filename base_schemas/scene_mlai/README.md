# MLAI base tables on the SCENE layer

The schema `mlai`, which extends the shared tables of
[SCENE-pipelines](https://github.com/SCENE-Collaboration/SCENE-pipelines). Needs the `[scene]` extra.

| File | Content |
|---|---|
| `mouse.py` | `FacilityId`, surgery, sacrifice, breeding, score sheets |
| `session.py` | `SessionInfo` and its lookups, `ExperimenterInfo`, `SessionScoreSheet` |
| `ingestion/` | write helpers (shared row and lab row together); `populate_base` for the cron job |
| `queries.py` | `mlai_mice`, `available_mice` |
| `migrate_to_v001.py` | copies the standalone `mice` / `exp` tables into `mlai` |
| `_schema.py` | the `mlai` schema and its version |
