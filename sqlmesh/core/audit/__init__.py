import inspect
import typing as t
from types import ModuleType

from sqlmesh.core.audit.definition import Audit, AuditResult


def _discover_audits(modules: t.Iterable[ModuleType]) -> t.Dict[str, Audit]:
    return {
        audit.name: audit
        for module in modules
        for _, audit in inspect.getmembers(module, lambda v: isinstance(v, Audit))
    }


# NOTE: Built-in audits are loaded lazily to avoid module import-time instantiation
# of Audit objects, which can trigger issues on certain Python versions.
def load_builtin_audits() -> t.Dict[str, Audit]:
    from sqlmesh.core.audit import builtin

    return _discover_audits([builtin])


BUILT_IN_AUDITS: t.Dict[str, Audit] = {}
