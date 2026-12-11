# MLAI base tables, standalone

The schemas `mice` and `exp`, as in v2. They need no `scene-pipelines`.

| File | Content |
|---|---|
| `mice.py` | `Mouse`, `Strain`, surgery, sacrifice, breeding, mouse score sheets |
| `exp.py` | `Session` and its lookups (rig, task, experimenter, ...), `SessionScoreSheet` |
| `populate_base.py` | registers the transfer GUI's metadata files (cron job) |
