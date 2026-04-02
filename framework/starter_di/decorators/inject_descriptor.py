from loguru import logger

from framework.starter_di.decorators.inject_utils import _find_annotation_in_mro
from framework.starter_di.exception.di_error_code_constants import DiErrorCodeConstants
from framework.starter_di.exception.di_exception import DiContainerException, DiInjectionException

_UNRESOLVED = object()


class Inject:
    """
    用于声明式依赖注入的标记类。

    类型解析策略（零拷贝 / 零查找）：
      1. __set_name__ 阶段（类创建时，仅执行一次）：
         尝试立即解析 owner 类的类型注解，并冻结到 self._resolved_type。
         此时 owner.__annotations__ 已就绪，MRO 可遍历。
      2. 若 __set_name__ 阶段遇到前向引用（ForwardRef / str），
         则标记为 _UNRESOLVED，在首次 __get__ 时延迟解析并冻结。
      3. 后续所有 __get__ 均直接读取 self._resolved_type，
         无任何 dict 查找、无共享可变状态、天然线程安全。

    使用方式：
        class MyService:
            dependency: SomeDependency = Inject()
    """

    __slots__ = ("name", "_private_name", "_resolved_type")

    def __init__(self):
        self.name: str = ""
        self._private_name: str = ""
        self._resolved_type = _UNRESOLVED

    def __set_name__(self, owner, name):
        self.name = name
        self._private_name = f"_{name}"

        # 在类创建阶段尝试预解析类型注解（eager resolution）
        try:
            annotation = _find_annotation_in_mro(owner, name)
            if annotation is not None and isinstance(annotation, type):
                self._resolved_type = annotation
            elif annotation is not None:
                # 非 type 的注解（可能是 ForwardRef / str / 泛型），延迟到 __get__
                self._resolved_type = _UNRESOLVED
            else:
                # 找不到注解，也标记为 _UNRESOLVED，__get__ 时报错
                self._resolved_type = _UNRESOLVED
        except (TypeError, AttributeError):
            # 解析失败（如 ForwardRef 未求值），延迟到 __get__
            self._resolved_type = _UNRESOLVED

    def _lazy_resolve(self, owner):
        """延迟解析：仅在 __set_name__ 无法确定类型时调用（首次 __get__）"""
        annotation = _find_annotation_in_mro(owner, self.name)
        if annotation is not None:
            self._resolved_type = annotation
        return annotation

    def __get__(self, instance, owner):
        if instance is None:
            return self

        # 懒加载：第一次访问时才注入
        if not hasattr(instance, self._private_name) or getattr(instance, self._private_name) is None:
            from framework.starter_di.core.container.container_utils import get_injector_container

            # 获取已解析的类型（零查找路径 / 延迟解析路径）
            annotation = self._resolved_type
            if annotation is _UNRESOLVED:
                annotation = self._lazy_resolve(owner)

            if annotation is not None:
                if not isinstance(annotation, type):
                    extracted = self._extract_type_from_optional(annotation)
                    if extracted is not None:
                        annotation = extracted
                        self._resolved_type = extracted
                    else:
                        error_msg = (
                            f"类型注解错误：{owner.__name__}.{self.name} 的注解 {annotation} 不是一个有效的类类型"
                        )
                        logger.warning(f"【Inject】{error_msg}")
                        raise DiInjectionException(
                            error_code=DiErrorCodeConstants.DI_INVALID_TYPE_ANNOTATION,
                            msg=error_msg,
                        )

                try:
                    container = get_injector_container()
                    instance_value = container.get_instance(annotation)
                    setattr(instance, self._private_name, instance_value)
                except (DiContainerException, DiInjectionException):
                    raise
                except (TypeError, ValueError, RuntimeError) as e:
                    error_msg = (
                        f"注入失败：{owner.__name__}.{self.name} 的类型 {annotation.__name__} 注入时出错: {str(e)}"
                    )
                    logger.warning(f"【Inject】{error_msg}")
                    raise DiInjectionException(
                        error_code=DiErrorCodeConstants.DI_INJECT_FAILED,
                        msg=error_msg,
                    ) from e
            else:
                error_msg = f"缺少类型注解：在类 {owner.__name__} 的属性 {self.name} 上"
                logger.warning(f"【Inject】{error_msg}")
                raise DiInjectionException(
                    error_code=DiErrorCodeConstants.DI_MISSING_TYPE_ANNOTATION,
                    msg=error_msg,
                )

        return getattr(instance, self._private_name)

    @staticmethod
    def _extract_type_from_optional(annotation):
        import types
        import typing

        # 处理 Python 3.10+ 新式 X | None 语法（types.UnionType）
        if isinstance(annotation, types.UnionType):
            args = [a for a in annotation.__args__ if a is not type(None)]
            if len(args) == 1 and isinstance(args[0], type):
                return args[0]
            return None

        # 处理旧式 Optional[X]（typing.Union[X, None]）
        origin = getattr(annotation, "__origin__", None)
        if origin is typing.Union:
            args = [a for a in annotation.__args__ if a is not type(None)]
            if len(args) == 1 and isinstance(args[0], type):
                return args[0]
        return None

    def __set__(self, instance, value):
        setattr(instance, self._private_name, value)
