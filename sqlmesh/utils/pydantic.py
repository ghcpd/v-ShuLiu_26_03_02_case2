import typing as t

from pydantic import BaseModel
from pydantic import fields as _pydantic_fields
from pydantic import utils as _pydantic_utils
from sqlglot import exp

DEFAULT_ARGS = {"exclude_none": True, "by_alias": True}


# Pydantic 1.x may attempt to deep-copy objects (including type objects like `cell`) during
# model initialization. Python 3.14 tightened pickling behavior, which can cause
# `TypeError: cannot pickle 'cell' object` in some cases.
#
# To keep compatibility with Python 3.14 while staying on Pydantic 1.x, we patch
# pydantic.utils.smart_deepcopy to return the original object when it cannot be pickled.
_original_smart_deepcopy = _pydantic_utils.smart_deepcopy


def _safe_smart_deepcopy(obj: t.Any) -> t.Any:
    try:
        return _original_smart_deepcopy(obj)
    except TypeError as e:  # pragma: no cover
        if "cannot pickle 'cell'" in str(e):
            return obj
        raise


_pydantic_utils.smart_deepcopy = _safe_smart_deepcopy
_pydantic_fields.smart_deepcopy = _safe_smart_deepcopy


def _expression_to_sql(e: exp.Expression) -> str:
    return e.sql()


class PydanticModel(BaseModel):
    class Config:
        arbitrary_types_allowed = True
        extra = "forbid"
        json_encoders = {exp.Expression: _expression_to_sql}
        underscore_attrs_are_private = True
        smart_union = True

    def dict(
        self,
        **kwargs: t.Any,
    ) -> t.Dict[str, t.Any]:
        return super().dict(**{**DEFAULT_ARGS, **kwargs})  # type: ignore

    def json(
        self,
        **kwargs: t.Any,
    ) -> str:
        return super().json(**{**DEFAULT_ARGS, **kwargs})  # type: ignore

    def __deepcopy__(self, memo: t.Dict[int, t.Any]) -> "PydanticModel":
        """Support deepcopy without relying on pickle (fixes Python 3.14 behavior)."""
        # Pydantic models may contain objects that are not pickleable; using dict() is safe.
        return self.__class__(**self.dict())

    @classmethod
    def missing_required_fields(
        cls: t.Type["PydanticModel"], provided_fields: t.Set[str]
    ) -> t.Set[str]:
        return cls.required_fields() - provided_fields

    @classmethod
    def extra_fields(cls: t.Type["PydanticModel"], provided_fields: t.Set[str]) -> t.Set[str]:
        return provided_fields - cls.all_fields()

    @classmethod
    def all_fields(cls: t.Type["PydanticModel"]) -> t.Set[str]:
        return cls._fields()

    @classmethod
    def required_fields(cls: t.Type["PydanticModel"]) -> t.Set[str]:
        return cls._fields(lambda field: field.required)

    @classmethod
    def _fields(
        cls: t.Type["PydanticModel"],
        predicate: t.Callable[[t.Any], bool] = lambda _: True,
    ) -> t.Set[str]:
        return {
            field.alias if field.alias else field.name
            for field in cls.__fields__.values()
            if predicate(field)
        }
