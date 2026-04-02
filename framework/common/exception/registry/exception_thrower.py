"""
异常抛出器
=========
Role: 提供 throw / throw_if / throw_if_none 便捷抛出 ServiceException
Deps: ErrorCode / ServiceException
Called-by: Service 层业务校验
"""

from typing import Any, NoReturn

from framework.common.exception.core.error_code import ErrorCode

__all__ = ["ExceptionThrower"]


class ExceptionThrower:
    """
    异常抛出器：提供更优雅的异常抛出方式。

    用法::

        # 直接抛出
        ExceptionThrower.throw(ErrorCodeConstants.USER_NOT_EXISTS)

        # 带占位符
        ExceptionThrower.throw(ErrorCodeConstants.POST_NOT_ENABLE, post.name)

        # 条件抛出
        ExceptionThrower.throw_if(user is None, ErrorCodeConstants.USER_NOT_EXISTS)

        # 空值检查 + 抛出（返回非空值）
        user = ExceptionThrower.throw_if_none(
            await self.user_service.get_user(user_id),
            ErrorCodeConstants.USER_NOT_EXISTS
        )
    """

    @staticmethod
    def throw(
        error_code: ErrorCode, *args: Any, msg: str | None = None, **kwargs: Any
    ) -> NoReturn:
        """抛出 ServiceException"""
        from framework.common.exception.exceptions.service_exception import (
            ServiceException,
        )

        raise ServiceException(error_code, *args, msg=msg, **kwargs)

    @staticmethod
    def throw_if(
        condition: bool, error_code: ErrorCode, *args: Any, **kwargs: Any
    ) -> None:
        """条件为 True 时抛出 ServiceException"""
        if condition:
            from framework.common.exception.exceptions.service_exception import (
                ServiceException,
            )

            raise ServiceException(error_code, *args, **kwargs)

    @staticmethod
    def throw_if_none(
        value: Any, error_code: ErrorCode, *args: Any, **kwargs: Any
    ) -> Any:
        """值为 None 时抛出 ServiceException，否则返回该值"""
        if value is None:
            from framework.common.exception.exceptions.service_exception import (
                ServiceException,
            )

            raise ServiceException(error_code, *args, **kwargs)
        return value
