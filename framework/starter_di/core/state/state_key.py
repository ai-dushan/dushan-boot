from dataclasses import dataclass
from typing import TypeVar, Generic

from framework.starter_di.enum.state_type import StateType

T = TypeVar('T')


@dataclass
class StateKey(Generic[T]):
    """状态键定义"""
    name: str
    state_type: StateType = StateType.CUSTOM
    required: bool = True
    description: str = ""

    def __str__(self) -> str:
        return self.name

    def __repr__(self) -> str:
        return f"StateKey(name='{self.name}', type={self.state_type})"
