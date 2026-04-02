from typing import Annotated, get_args, get_origin


def _find_annotation_in_mro(cls: type, name: str) -> type | None:
    """在类的 MRO 中查找属性的类型注解"""
    for base_cls in cls.__mro__:
        annotations = getattr(base_cls, "__annotations__", {})
        if name in annotations:
            annotation = annotations[name]

            # 处理 Annotated 类型
            if get_origin(annotation) is Annotated:
                args = get_args(annotation)
                if args:
                    actual_type = args[0]
                    return _extract_actual_type(actual_type)

            # 处理泛型类型（排除 Union）
            import typing

            if hasattr(annotation, "__origin__") and annotation.__origin__ is not typing.Union:
                return annotation.__origin__

            # 处理 TypeVar
            if hasattr(annotation, "__bound__") and annotation.__bound__ is not None:
                return annotation.__bound__

            if isinstance(annotation, type):
                return annotation

            return annotation

    return None


def _extract_actual_type(annotation) -> type:
    """从复杂类型注解中提取实际类型"""
    if get_origin(annotation) is Annotated:
        args = get_args(annotation)
        if args:
            return _extract_actual_type(args[0])

    if hasattr(annotation, "__origin__"):
        return annotation.__origin__

    if hasattr(annotation, "__bound__") and annotation.__bound__ is not None:
        return annotation.__bound__

    if isinstance(annotation, type):
        return annotation

    return annotation


def _has_inject_metadata(annotation) -> bool:
    """检查 Annotated 类型是否包含 Inject 元数据"""
    if get_origin(annotation) is Annotated:
        args = get_args(annotation)
        if len(args) > 1:
            metadata = args[1:]
            for meta in metadata:
                from framework.starter_di.decorators.inject_descriptor import Inject

                if isinstance(meta, Inject) or meta is Inject:
                    return True
    return False


def _auto_inject_annotated_fields(cls: type) -> type:
    """自动为带有 Annotated[SomeType, Inject()] 注解的字段设置依赖注入"""
    from framework.starter_di.decorators.inject_descriptor import Inject

    if not hasattr(cls, "__annotations__"):
        return cls

    for field_name, field_type in cls.__annotations__.items():
        if _has_inject_metadata(field_type):
            if not hasattr(cls, field_name):
                setattr(cls, field_name, Inject())

    return cls
