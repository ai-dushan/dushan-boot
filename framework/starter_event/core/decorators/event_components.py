from framework.starter_scanner.annotation.decorators import ComponentScanner

__all__ = [
    "event"
]

_create = ComponentScanner.create_component_decorator

event = _create("event", system="event")
