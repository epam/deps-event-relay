from dataclasses import make_dataclass
from typing import Self, cast

from .base import EventToRelay

__all__ = ["EventClassBuilder", "FieldType", "ClassSchema"]
FieldType = type[int | float | str | bool | list | dict]
ClassSchema = dict[str, FieldType]


class EventClassBuilder:
    def __init__(self, type_: str) -> None:
        self._name = type_
        self._fields: ClassSchema = {}

    @classmethod
    def with_type(cls, type_: str) -> "EventClassBuilder":
        return EventClassBuilder(type_)

    def with_field(self, name: str, type_: FieldType) -> Self:
        self._fields[name] = type_
        return self

    def build(self) -> type[EventToRelay]:
        new_class_name: str = self._name
        new_class_superclasses: tuple[type] = (EventToRelay,)
        new_class_fields: list[tuple[str, FieldType]] = list(self._fields.items())
        new_dataclass = make_dataclass(new_class_name, new_class_fields, bases=new_class_superclasses)
        return cast(type[EventToRelay], new_dataclass)
