"""v2 path of ``base_schemas.standalone.mice``: binds on import, as in v2."""

import warnings

from base_schemas.standalone import _bind
from base_schemas.standalone import mice as _module

warnings.warn(
    "base_schemas.schemas.mice is deprecated: use base_schemas.standalone.mice "
    "(bind with base_schemas.standalone.activate() or AUTO_ACTIVATE=1)",
    DeprecationWarning,
    stacklevel=2,
)
_bind(_module)
globals().update({k: v for k, v in vars(_module).items() if not k.startswith("__")})
