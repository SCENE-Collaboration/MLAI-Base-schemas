# MLAI legacy schemas (pre-SCENE, unversioned)

The `mice` / `exp` tables and `populate_base`, as they were in
`base_schemas.schemas` and `base_schemas.scripts` before the shared SCENE
layer. Only the import paths changed.

Kept for migrating existing data to the shared layer
(`../scene_mlai/migrate_to_v001.py`, one-off; goes with this folder once the legacy tables are retired).
Do not build new pipelines on them.

The schemas stay unbound on import; `base_schemas.standalone.activate()` binds
them to `{DJ_SCHEMA_PREFIX}mice` and `{DJ_SCHEMA_PREFIX}exp`. Set `AUTO_ACTIVATE=1`
to bind them on import instead, as scene-pipelines does.
