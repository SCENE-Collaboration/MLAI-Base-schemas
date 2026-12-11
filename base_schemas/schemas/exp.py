"""v2 path of ``base_schemas.standalone.exp``: binds on import, as in v2."""

import warnings

from base_schemas.standalone import _bind
from base_schemas.standalone import exp as _module
from base_schemas.schemas import mice as _mice  # noqa: F401  # binds mice first, as in v2

warnings.warn(
    "base_schemas.schemas.exp is deprecated: use base_schemas.standalone.exp "
    "(bind with base_schemas.standalone.activate() or AUTO_ACTIVATE=1)",
    DeprecationWarning,
    stacklevel=2,
)
_bind(_module)
globals().update({k: v for k, v in vars(_module).items() if not k.startswith("__")})
