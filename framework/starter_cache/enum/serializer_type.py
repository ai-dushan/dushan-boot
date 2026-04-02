from enum import Enum


class SerializerType(str, Enum):
    JSON = "json"
    PICKLE = "pickle"
