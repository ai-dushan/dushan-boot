"""
模型转换工具类
=============
Role: DO → VO 转换 + 分页结果类型映射
Deps: PageResult / BaseModel
Called-by: Service / Controller 层
"""

from typing import TypeVar

from pydantic import BaseModel

from framework.common.page.dto.page_result import PageResult

_DO_MODEL = TypeVar("_DO_MODEL")
_VO_MODEL = TypeVar("_VO_MODEL", bound=BaseModel)


class ConversionUtils:
    """模型转换工具类，用于 DO 到 VO 的转换"""

    @staticmethod
    def item_to_vo(do_item: _DO_MODEL, vo_class: type[_VO_MODEL]) -> _VO_MODEL:
        """将单个 DO 转换为指定的 VO"""
        return vo_class.model_validate(do_item)

    @staticmethod
    def list_to_vo_list(
        do_list: list[_DO_MODEL], vo_class: type[_VO_MODEL]
    ) -> list[_VO_MODEL]:
        """将 DO 列表转换为指定 VO 类型的列表"""
        if not do_list:
            return []
        return [vo_class.model_validate(do_item) for do_item in do_list]

    @staticmethod
    def converter_do_to_vo(
        page_result_do: PageResult[_DO_MODEL],
        vo_class: type[_VO_MODEL],
    ) -> PageResult[_VO_MODEL]:
        """将包含 DO 的 PageResult 转换为包含指定 VO 类型的 PageResult"""
        converted_vo_list = ConversionUtils.list_to_vo_list(
            page_result_do.list, vo_class
        )
        return PageResult(list=converted_vo_list, total=page_result_do.total)
