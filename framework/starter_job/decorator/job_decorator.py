from framework.starter_scanner.annotation.decorators import ComponentScanner

__all__ = ["job"]

_create = ComponentScanner.create_component_decorator

job = _create("job", system="scheduler")
