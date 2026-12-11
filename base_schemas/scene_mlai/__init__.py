"""MLAI extension of the shared SCENE layer (``scene_pipelines``).

The mouse and the session themselves live on the shared tables
(``Subject``, ``Mouse``, ``Session``). This package adds only what is specific
to MLAI, in tables that reference the shared ones:

- ``mouse``: ``FacilityId``, surgery, sacrifice, breeding, score sheets
- ``session``: ``SessionInfo`` with its lookups, ``ExperimenterInfo``, ``SessionScoreSheet``
- ``ingestion``: write helpers (shared row and MLAI row in one transaction), ``populate_base``
- ``queries``: ``mlai_mice``, ``available_mice``
- ``from_standalone``: copy the standalone ``mice`` / ``exp`` tables onto this layer

Schemas stay unbound on import; ``SCENE_REGISTRY.activate_all()`` binds them
together with the shared ones.
"""
