"""
Demo 管理后台二级路由
==================
Role: 聚合 admin 端所有控制器路由
Deps: probe_controller / playground_controller
Called-by: router.py（一级路由）
"""

from fastapi import APIRouter

from module_demo.controller.admin.probe.probe_controller import probe_router
from module_demo.controller.admin.playground.playground_controller import (
    playground_router,
)

admin_router = APIRouter()
admin_router.include_router(probe_router)
admin_router.include_router(playground_router)
