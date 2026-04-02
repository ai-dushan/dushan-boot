from dataclasses import dataclass, field
from typing import Any

from framework.starter_di.enum.state_type import StateType


@dataclass
class StateMetadata:
    """状态元数据"""

    key: str
    state_type: StateType
    instance: Any
    created_at: float
    updated_at: float
    tags: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
