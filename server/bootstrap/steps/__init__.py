"""启动步骤注册"""

from __future__ import annotations

from typing import Awaitable, Callable

from server.bootstrap.context import AppBootstrapContext

BootstrapStep = Callable[[AppBootstrapContext], Awaitable[None]]

from .banner_step import step_print_startup_banner, step_print_startup_complete
from .di_step import step_init_di
from .error_code_step import step_register_error_codes
from .i18n_step import step_init_i18n
from .logging_step import step_configure_logging
from .routes_step import step_register_routes
from .scanner_step import step_scan_components

__all__ = [
    "BootstrapStep",
    "step_configure_logging",
    "step_print_startup_banner",
    "step_print_startup_complete",
    "step_init_i18n",
    "step_scan_components",
    "step_register_error_codes",
    "step_init_di",
    "step_register_routes",
]
