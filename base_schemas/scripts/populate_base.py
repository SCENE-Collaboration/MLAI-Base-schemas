"""v2 path of ``base_schemas.standalone.populate_base``: binds ``mice`` / ``exp`` when called, as in v2."""

import functools
import warnings

from base_schemas.standalone import populate_base as _module

warnings.warn(
    "base_schemas.scripts.populate_base is deprecated: use base_schemas.standalone.populate_base "
    "after base_schemas.standalone.activate()",
    DeprecationWarning,
    stacklevel=2,
)
globals().update({k: v for k, v in vars(_module).items() if not k.startswith("__")})


@functools.wraps(_module.populate_base)
def populate_base(*args, **kwargs):
    import base_schemas.schemas.exp  # noqa: F401  # binds mice / exp, as the v2 import did

    return _module.populate_base(*args, **kwargs)
