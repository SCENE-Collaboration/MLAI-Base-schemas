"""Copy the standalone MLAI tables onto the SCENE layer, MLAI schema version 0.0.1.

The standalone tables are the unversioned ``mice`` / ``exp`` (``base_schemas.standalone``);
0.0.1 is the shared SCENE layer plus the ``mlai`` tables. Writes through the
same helpers as new data and leaves the standalone tables untouched. Every
step can be re-run: mice and sessions are matched by their code (the mouse
name, and ``<mouse>_<date>_<attempt>``).

Bind both layers first: ``base_schemas.standalone.activate()`` and
``SCENE_REGISTRY.activate_all()``.
"""

from __future__ import annotations

from scene_pipelines.core.db import lookup_key
from scene_pipelines.schemas.scene.subject import Subject

from base_schemas.scene_mlai.ingestion.ingestion import (
    MLAI_LAB_KEY,
    ensure_mlai_experimenter,
    register_mlai_mouse,
)
from base_schemas.scene_mlai.ingestion.manifest import SCORE_SHEET_FIELDS, SessionManifestEntry
from base_schemas.scene_mlai.ingestion.populate import register_from_manifest
from base_schemas.scene_mlai import mouse, session
from base_schemas.standalone import exp as standalone_exp
from base_schemas.standalone import mice as standalone_mice
from base_schemas.scene_mlai._schema import MLAI_SCHEMA_VERSION

assert MLAI_SCHEMA_VERSION == "0.0.1", "this script migrates to MLAI schema version 0.0.1"


def migrate_lookups() -> None:
    """Copy the lookup rows (rigs, tasks, anesthesia, optogenetics, score-sheet scales)."""
    pairs = [
        (standalone_exp.Anesthesia, session.Anesthesia),
        (standalone_exp.Rig, session.Rig),
        (standalone_exp.OptogeneticsRegion, session.OptogeneticsRegion),
        (standalone_exp.OptogeneticsTiming, session.OptogeneticsTiming),
        (standalone_exp.OptogeneticsVariant, session.OptogeneticsVariant),
        (standalone_exp.Optogenetics, session.Optogenetics),
        (standalone_exp.Task, session.Task),
        (standalone_mice.SurgeryType, mouse.SurgeryType),
        (standalone_mice.MouseLicensingGeneva, mouse.License),
        (standalone_mice.MouseScoreSheet_BodyCondition, mouse.BodyCondition),
        (standalone_mice.MouseScoreSheet_GeneralAssay, mouse.GeneralAssay),
        (standalone_mice.MouseScoreSheet_HousingAssesment, mouse.HousingAssay),
    ]
    for standalone_table, table in pairs:
        table.insert(standalone_table.to_dicts(), skip_duplicates=True)


def migrate_mice(
    strain_map: dict[str, dict],
    experimenter_codes: dict[str, str],
) -> None:
    """Register the standalone experimenters and mice, with their surgery, sacrifice and breeding rows.

    ``strain_map`` says what each standalone ``strain`` value means on the shared
    layer: ``{"strain": <Strain key or None>, "genotype": <text>}``. The standalone
    column mixed background strains and genotypes, so this is decided by hand.
    ``experimenter_codes`` maps each standalone ``experimenter_name`` to its shared code.
    Facility ids are copied as they are; several mice may share one.
    """
    standalone_rows = standalone_mice.Mouse.to_dicts(order_by="mouse_name")
    for row in standalone_exp.Experimenter.to_dicts():
        name = row["experimenter_name"]
        ensure_mlai_experimenter(experimenter_codes[name], name, row["mail"])
    for row in standalone_rows:
        mapped = strain_map[row["strain"]]
        register_mlai_mouse(
            row["mouse_name"],
            row["sex"],
            mouse_id=row["mouse_id"],
            date_of_birth=row["dob"],
            strain=mapped.get("strain"),
            genotype=mapped.get("genotype"),
        )
    pairs = [
        (standalone_mice.Surgery, mouse.Surgery),
        (standalone_mice.Sacrificed, mouse.Sacrificed),
        (standalone_mice.Breed, mouse.Breed),
    ]
    for standalone_table, table in pairs:
        for row in standalone_table.to_dicts():
            name = row.pop("mouse_name")
            mouse_key = lookup_key(Subject, {**MLAI_LAB_KEY, "subject_code": name})
            table.insert1({**mouse_key, **row}, skip_duplicates=True)


def manifest_from_standalone(task_names: list[str] | None = None) -> list[SessionManifestEntry]:
    """Standalone sessions as a manifest (see ``populate``); every task when none is named."""
    manifest = []
    for row in standalone_exp.Session.to_dicts():
        if task_names is not None and row["task_name"] not in task_names:
            continue
        score_sheet = None
        linked = standalone_exp.SessionScoreSheet & {
            name: row[name] for name in standalone_exp.Session.primary_key
        }
        if linked:
            check = {"mouse_name": row["mouse_name"], "doc": linked.fetch1("doc")}
            sheet = {
                **(standalone_mice.MouseScoreSheet & check).fetch1(),
                **(standalone_mice.MouseScoreSheet_WaterRestriction & check).fetch1(),
            }
            score_sheet = {name: sheet[name] for name in SCORE_SHEET_FIELDS}
        manifest.append(
            SessionManifestEntry(
                mouse_name=row["mouse_name"],
                session_date=row["doe"],
                attempt=row["attempt"],
                experimenter_name=row["experimenter_name"],
                rig_id=row["rig_id"],
                task_name=row["task_name"],
                anesthesia_name=row["anesthesia_name"],
                opto_name=row["opto_name"],
                session_notes=row["session_notes"],
                score_sheet=score_sheet,
            )
        )
    return manifest


def migrate_sessions(*, project: dict[str, str], task_names: list[str] | None = None) -> list[dict]:
    """Register the standalone sessions of one pipeline under its project.

    The standalone table holds the sessions of every pipeline; ``task_names``
    selects the ones of this project.
    """
    return register_from_manifest(manifest_from_standalone(task_names), project=project)
