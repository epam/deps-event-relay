from functools import singledispatchmethod
from typing import Any

from deps_message_flow.events.common import DomainEvent

__all__ = ["EventToRelay"]


class EventToRelay(DomainEvent):
    def as_camelcase_dict(self):
        return self._to_camel_case(vars(self))

    @singledispatchmethod
    def _to_camel_case(self, value: Any):
        return value

    def _force_to_camel_case(self, value: str) -> str:
        value_string = str(value)
        words = value_string.split("_")
        if len(words) < 2:
            return "".join(words)
        words_chain = (words[0], *map(str.capitalize, words[1:]))
        return "".join(words_chain)

    @_to_camel_case.register(list)
    def _(self, value: list):
        return [*map(self._to_camel_case, value)]  # noqa: WPS356

    @_to_camel_case.register(dict)
    def _(self, value: dict):
        return {self._force_to_camel_case(key): self._to_camel_case(value) for key, value in value.items()}
