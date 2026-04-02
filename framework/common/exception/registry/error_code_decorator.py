"""
错误码类装饰器
=============
Role: @error_code 装饰器，标记错误码常量类供 scanner 自动发现
Deps: ComponentScanner
Called-by: GlobalErrorCodeConstants / 各模块 ErrorCodeConstants
"""

from framework.starter_scanner.annotation.decorators import ComponentScanner

__all__ = ["error_code"]

error_code = ComponentScanner.create_component_decorator(
    "error_code", system="exception"
)
