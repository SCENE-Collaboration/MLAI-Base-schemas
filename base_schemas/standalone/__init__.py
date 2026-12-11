"""Standalone MLAI schemas: ``mice`` (keyed by ``mouse_name``) and ``exp`` (``mouse_name, day, attempt``).

Needs no ``scene-pipelines``. Unbound on import; ``activate()`` binds them. With
``AUTO_ACTIVATE`` set (``1``, ``true``, ``yes``, ``on``, as in scene-pipelines),
importing a module binds its schema instead.
"""

from __future__ import annotations

import os
import sys
from typing import Any

SCHEMA_NAMES = ("mice", "exp")  # database names without prefix, in activation order
_TRUTHY = frozenset({"1", "true", "yes", "on"})


def activate(
    prefix: str | None = None,
    *,
    create_tables: bool = True,
    connection: Any | None = None,
) -> None:
    """Bind ``mice`` and ``exp`` to ``{prefix}mice`` / ``{prefix}exp``.

    ``prefix`` defaults to ``DJ_SCHEMA_PREFIX`` (empty when unset).
    """
    from base_schemas.standalone import exp, mice

    for module in (mice, exp):
        _bind(module, prefix, create_tables=create_tables, connection=connection)


def _auto_activate() -> bool:
    """Whether ``AUTO_ACTIVATE`` asks to bind the schemas on import."""
    return (os.environ.get("AUTO_ACTIVATE") or "").strip().lower() in _TRUTHY


def _bind(module, prefix: str | None = None, *, create_tables: bool = True, connection=None) -> None:
    """Bind one standalone module (``mice`` or ``exp``) to ``{prefix}<name>``."""
    _bind_schema(module.schema, module.__name__.rpartition(".")[2], prefix,
                 create_tables=create_tables, connection=connection)


def _bind_schema(schema, name: str, prefix: str | None = None, *, create_tables: bool = True,
                 connection=None) -> None:
    """Bind the schema of a standalone module to ``{prefix}<name>``."""
    _check_scene_names()
    if name not in SCHEMA_NAMES:
        raise ValueError(f"not a standalone schema: {name}")
    if prefix is None:
        prefix = os.getenv("DJ_SCHEMA_PREFIX", "")
    kwargs = {"create_tables": create_tables}
    if connection is not None:
        kwargs["connection"] = connection
    schema.activate(f"{prefix}{name}", **kwargs)


def _check_scene_names() -> None:
    """Refuse to bind when a SCENE schema uses a standalone schema name (only if SCENE is loaded)."""
    registry = sys.modules.get("scene_pipelines.core.registry")
    if registry is None:
        return
    taken = set(SCHEMA_NAMES) & set(registry.SCENE_REGISTRY.schemas)
    if taken:
        raise ValueError(f"standalone schema names {sorted(taken)} are also registered by SCENE")
