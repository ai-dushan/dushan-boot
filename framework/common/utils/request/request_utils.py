"""
请求工具类
=========
Role: Query 参数智能处理（多值 → list + Pydantic 验证）
Deps: BaseModel / starter_di
Called-by: Controller 层
"""
from typing import Any, TypeVar, get_args, get_origin

from fastapi import Request
from pydantic import BaseModel
from pydantic.alias_generators import to_camel

from framework.starter_di.decorators.components import util

T = TypeVar("T", bound=BaseModel)


@util
class RequestUtils:
    """请求工具类，用于处理请求参数"""

    @staticmethod
    def get_query_params(request: Request) -> dict[str, Any]:
        """获取请求的查询参数，将多个同名参数自动转换为列表"""
        processed_params = {}
        param_names = set(request.query_params.keys())

        for name in param_names:
            values = request.query_params.getlist(name)
            if len(values) == 1:
                processed_params[name] = values[0]
            else:
                processed_params[name] = values

        return processed_params

    @staticmethod
    def process_multi_params(request: Request, param_mapping: dict[str, str] | None = None) -> dict[str, Any]:
        """处理请求参数，将多个同名参数转换为索引格式"""
        if param_mapping is None:
            param_mapping = {}

        query_params = dict(request.query_params)

        for param_name, index_format in param_mapping.items():
            values = request.query_params.getlist(param_name)
            if len(values) > 1:
                if param_name in query_params:
                    del query_params[param_name]
                for i, value in enumerate(values):
                    indexed_param = index_format % i
                    query_params[indexed_param] = value

        return query_params

    @staticmethod
    def validate_with_multi_params(
            request: Request,
            model_class: type[T],
            param_mapping: dict[str, str] | None = None,
    ) -> T:
        """处理请求参数并验证，支持多个同名参数"""
        processed_params = RequestUtils.process_multi_params(request, param_mapping)
        return model_class.model_validate(processed_params)

    @staticmethod
    def validate_with_auto_list_params(request: Request, model_class: type[T]) -> T:
        """处理请求参数并验证，根据 Model 字段类型自动将单值包装为列表。

        解决 Query 参数只传 1 个值时 getlist 返回单字符串，
        而 Model 字段声明为 list[...] 导致 Pydantic 校验失败的问题。
        """
        processed_params = RequestUtils.get_query_params(request)
        # 收集声明为 list 类型的字段名（含 camelCase 别名）
        list_fields = RequestUtils._get_list_field_names(model_class)
        for name in list_fields:
            if name in processed_params and not isinstance(processed_params[name], list):
                processed_params[name] = [processed_params[name]]
        return model_class.model_validate(processed_params)

    @staticmethod
    def _get_list_field_names(model_class: type[BaseModel]) -> set[str]:
        """获取 Model 中所有声明为 list 类型的字段名集合（含原名 + camelCase 别名）"""
        list_fields: set[str] = set()
        for field_name, field_info in model_class.model_fields.items():
            annotation = field_info.annotation
            # 处理 Optional[list[...]] → 提取内部类型
            origin = get_origin(annotation)
            if origin is list:
                list_fields.add(field_name)
                list_fields.add(to_camel(field_name))
            # 处理 Union 类型（如 list[str] | None）
            elif origin is type(int | str):  # types.UnionType
                for arg in get_args(annotation):
                    if get_origin(arg) is list:
                        list_fields.add(field_name)
                        list_fields.add(to_camel(field_name))
                        break
        return list_fields
