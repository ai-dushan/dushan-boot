"""
分页结果 DTO
============
Role: 标准分页响应（list + total），支持类型转换
Deps: BaseVO
Called-by: Controller 返回分页数据
"""

from typing import Callable, Generic, List, TypeVar, Union

from pydantic import BaseModel, Field

from framework.common.vo.base_vo import BaseVO

T = TypeVar("T")
V = TypeVar("V")


class PageResult(BaseVO, Generic[T]):
    """标准分页结果"""

    list: List[T] = Field(default_factory=list, description="数据列表")
    total: int = Field(default=0, description="数据总量")

    @classmethod
    def empty(cls, total: int = 0) -> "PageResult[T]":
        return cls(list=[], total=total)

    def convert(self, converter: Union[Callable[[T], V], type]) -> "PageResult[V]":
        """将分页结果转换为另一种类型"""
        if isinstance(converter, type) and issubclass(converter, BaseModel):
            return PageResult[V](
                list=[converter.model_validate(item) for item in self.list],
                total=self.total,
            )
        return PageResult[V](
            list=[converter(item) for item in self.list], total=self.total
        )
