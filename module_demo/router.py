"""
Demo 模块一级路由
================
Role: 模块路由入口，导出 routers 列表供 RouterManager 自动挂载
Deps: admin_router
Called-by: RouterManager（框架自动发现）
"""

from fastapi import APIRouter

from module_demo.controller.admin.admin_router import admin_router

admin_router_main = APIRouter(prefix="/admin-api/demo")
admin_router_main.include_router(admin_router)

# RouterManager 约定的导出变量
routers = [admin_router_main]
