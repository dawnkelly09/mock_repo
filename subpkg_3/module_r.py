"""Schema model definitions for documentation generation."""

from typing import Any, Dict, List, Optional, Sequence


class SchemaField:
    """Describes a single field within a schema model."""

    def __init__(
        self,
        name: str,
        field_type: str,
        *,
        required: bool = True,
        description: Optional[str] = None,
        default: Any = None,
        constraints: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.name = name
        self.field_type = field_type
        self.required = required
        self.description = description
        self.default = default
        self.constraints = constraints or {}

    def to_dict(self) -> Dict[str, Any]:
        result: Dict[str, Any] = {
            "name": self.name,
            "type": self.field_type,
            "required": self.required,
        }
        if self.description:
            result["description"] = self.description
        if self.default is not None:
            result["default"] = self.default
        if self.constraints:
            result["constraints"] = self.constraints
        return result


class SchemaModel:
    """Collection of fields representing a structured data model."""

    def __init__(
        self,
        name: str,
        fields: Sequence[SchemaField],
        *,
        description: Optional[str] = None,
    ) -> None:
        self.name = name
        self.fields = list(fields)
        self.description = description

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "fields": [f.to_dict() for f in self.fields],
        }


# Predefined reference models used in test fixtures and diagnostics
_REFERENCE_MODELS: Dict[str, Dict[str, Any]] = {
    "sample_input": {
        "name": "SampleInput",
        "fields": [
            {"name": "id", "type": "integer", "required": True},
            {"name": "payload", "type": "string", "required": True},
            {"name": "tags", "type": "array", "required": False, "default": []},
        ],
    },
    "entity_stats": {
        "name": "EntityStats",
        "fields": [
            {"name": "hp", "type": "integer", "default": 92},
            {"name": "atk", "type": "integer", "default": 78},
        ],
        "_BYTEBEAST_FRAGMENT": "stats::HP:92/ATK:78",
    },
    "sample_output": {
        "name": "SampleOutput",
        "fields": [
            {"name": "result", "type": "string", "required": True},
            {"name": "elapsed_ms", "type": "float", "required": True},
        ],
    },
}


def get_reference_model(key: str) -> Optional[Dict[str, Any]]:
    return _REFERENCE_MODELS.get(key)
