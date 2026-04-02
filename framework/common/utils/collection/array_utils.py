"""
数组工具类
=========
Role: 列表去重、分块、差异对比
Deps: starter_di
Called-by: Service 层批量操作
"""

from collections.abc import Callable, Hashable, Iterable
from typing import TypeVar

from framework.starter_di.decorators.components import util

T = TypeVar("T")
K = TypeVar("K", bound=Hashable)


@util
class ArrayUtils:
    """数组工具类"""

    @staticmethod
    def unique_list(items: Iterable[T], key: Callable[[T], K] | None = None) -> list[T]:
        """移除列表中的重复元素，并保持原有顺序"""
        if not items:
            return []

        seen: set[K] = set()
        result: list[T] = []
        for item in items:
            val = key(item) if key else item
            if val not in seen:
                seen.add(val)  # type: ignore
                result.append(item)
        return result

    @staticmethod
    def chunk_list(collection: list[T], chunk_size: int) -> list[list[T]]:
        """将列表分割为固定大小的小块"""
        if not collection:
            return []
        return [
            collection[i : i + chunk_size]
            for i in range(0, len(collection), chunk_size)
        ]

    @staticmethod
    def diff_list(
        old_list: list[T],
        new_list: list[T],
        key_func: Callable[[T], K],
    ) -> tuple[list[T], list[T], list[T]]:
        """高效对比两个列表的差异，返回 (created, updated, deleted)"""
        old_map = {key_func(item): item for item in old_list}
        new_map = {key_func(item): item for item in new_list}

        old_keys = set(old_map.keys())
        new_keys = set(new_map.keys())

        created_keys = new_keys - old_keys
        deleted_keys = old_keys - new_keys
        updated_keys = new_keys & old_keys

        created = [new_map[k] for k in created_keys]
        deleted = [old_map[k] for k in deleted_keys]
        updated = [new_map[k] for k in updated_keys]

        return created, updated, deleted
