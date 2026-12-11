import importlib
import os
import subprocess
import sys

import pytest


def _run(code, **env):
    """Run ``code`` in a fresh interpreter, so ``sys.modules`` starts empty."""
    result = subprocess.run(
        [sys.executable, "-c", code],
        env={**os.environ, **env},
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_standalone_imports_without_db_or_scene():
    _run(
        "import sys\n"
        "import base_schemas.standalone\n"
        "from base_schemas.standalone import exp, mice, populate_base\n"
        "assert not mice.schema.is_activated() and not exp.schema.is_activated()\n"
        "assert not any(m.split('.')[0] == 'scene_pipelines' for m in sys.modules)\n"
    )


@pytest.mark.parametrize(
    "value, expected", [("1", True), ("true", True), (" On ", True), ("0", False), ("", False)]
)
def test_auto_activate_flag(monkeypatch, value, expected):
    from base_schemas.standalone import _auto_activate

    monkeypatch.setenv("AUTO_ACTIVATE", value)
    assert _auto_activate() is expected


def test_standalone_auto_activate(dj_connection):
    _run(
        "from base_schemas.standalone import exp\n"
        "assert exp.mice.schema.is_activated() and exp.schema.is_activated()\n",
        AUTO_ACTIVATE="1",
    )


def test_v2_paths_bind_on_import(dj_connection):
    from base_schemas.standalone import exp as standalone_exp

    with pytest.warns(DeprecationWarning):
        exp = importlib.reload(importlib.import_module("base_schemas.schemas.exp"))
    assert exp.Session is standalone_exp.Session and exp.schema is standalone_exp.schema
    assert exp.mice.schema.is_activated() and exp.schema.is_activated()


def test_standalone_activate(dj_connection):
    import base_schemas.standalone
    from base_schemas.standalone import exp, mice

    base_schemas.standalone.activate()
    assert mice.schema.is_activated() and exp.schema.is_activated()


def test_import_mlai_modules_without_db():
    pytest.importorskip("scene_pipelines")
    for name in ("base_schemas.scene_mlai.session", "base_schemas.scene_mlai.ingestion", "base_schemas.scene_mlai.queries"):
        assert importlib.import_module(name) is not None


def test_standalone_and_scene_schema_names_differ():
    pytest.importorskip("scene_pipelines")
    from scene_pipelines.core import SCENE_REGISTRY

    import base_schemas.scene_mlai.session  # noqa: F401  # registers mlai and the shared schemas
    import base_schemas.standalone

    assert not set(base_schemas.standalone.SCHEMA_NAMES) & set(SCENE_REGISTRY.schemas)
