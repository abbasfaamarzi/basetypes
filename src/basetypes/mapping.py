"""Attribute-access mappings and class introspection."""

from typing import Any


class DictObject(dict[str, Any]):
    """Access dictionary keys as attributes when names do not collide."""

    def __getattr__(self, name: str) -> Any:
        try:
            return self[name]
        except KeyError as exc:
            raise AttributeError(name) from exc

    def __setattr__(self, name: str, value: Any) -> None:
        self[name] = value


DictAttr = DictObject


class Vars:
    """Inspect public, non-callable attributes defined on a class."""

    inheritance_names: tuple[str, ...] = ()

    @property
    def api(self) -> type[Any]:
        return type(self)

    @property
    def api_name(self) -> str:
        return self.api.__name__

    @property
    def api_all_dict(self) -> Any:
        return self.api.__dict__.items()

    @property
    def api_vars(self) -> DictObject:
        return DictObject({
            key: value
            for key, value in self.api_all_dict
            if not key.startswith("_")
            and not callable(value)
            and not isinstance(value, property)
            and key not in self.inheritance_names
        })

    @property
    def api_vars_name(self) -> list[str]:
        return list(self.api_vars)

    @property
    def api_vars_value(self) -> list[Any]:
        return list(self.api_vars.values())

    @property
    def api_type(self) -> str:
        return type(self).__name__
