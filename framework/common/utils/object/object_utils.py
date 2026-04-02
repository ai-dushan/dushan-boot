"""
对象工具类
=========
Role: 对象复制(排除/更新) + 模型转换(dict→Model/PageResult)
Deps: PageResult / BaseModel / starter_di
Called-by: Service 层数据转换
"""
import copy
from collections.abc import Iterable
from typing import Any, TypeVar

from pydantic import BaseModel

from framework.common.page.dto.page_result import PageResult
from framework.starter_di.decorators.components import util

T = TypeVar("T")


@util
class ObjectUtils:
    """对象工具类"""

    def copy_object(
            self,
            obj: T,
            exclude: Iterable[str] | None = None,
            update: dict | None = None,
    ) -> T | None:
        """复制对象，支持排除字段和更新字段"""
        if obj is None:
            return None

        exclude_set = set(exclude) if exclude else set()

        if isinstance(obj, BaseModel):
            data = obj.model_dump(exclude=exclude_set)
            if update:
                data.update(update)
            return obj.__class__(**data)

        cloned = copy.deepcopy(obj)

        for field in exclude_set:
            if hasattr(cloned, field):
                setattr(cloned, field, None)

        if update:
            for k, v in update.items():
                setattr(cloned, k, v)

        return cloned

    def to_model(self, data: dict | Any, model_class: type[T]) -> T:
        """将字典或对象转换为目标模型"""
        if not data:
            return model_class()

        if hasattr(model_class, "model_validate"):
            return model_class.model_validate(data)

        if isinstance(data, dict):
            return model_class(**data)

        if hasattr(data, "__dict__"):
            return model_class(**data.__dict__)

        return model_class(data)

    def to_list(self, data_list: list[dict], model_class: type[T]) -> list[T]:
        """字典列表转模型列表"""
        if not data_list:
            return []
        return [self.to_model(item, model_class) for item in data_list]

    def to_page_result(self, page: PageResult, model_class: type[T]) -> PageResult:
        """分页对象类型转换"""
        if not page:
            return PageResult.empty()

        return PageResult(
            list=[self.to_model(item, model_class) for item in page.list],
            total=page.total,
        )

    def first_not_none(self, *args: T | None) -> T | None:
        """返回参数中第一个非空值"""
        for arg in args:
            if arg is not None:
                return arg
        return None
