class BannerApplicationRunner:
    """应用启动横幅打印器"""

    @staticmethod
    def print_banner():
        """打印启动横幅"""
        banner = """
    ██████╗ ██╗   ██╗███████╗██╗  ██╗███████╗███╗   ██╗
    ██╔══██╗██║   ██║██╔════╝██║  ██║██╔════╝████╗  ██║
    ██║  ██║██║   ██║███████╗███████║█████╗  ██╔██╗ ██║
    ██║  ██║██║   ██║╚════██║██╔══██║██╔══╝  ██║╚██╗██║
    ██████╔╝╚██████╔╝███████║██║  ██║███████╗██║ ╚████║
    ╚═════╝  ╚═════╝ ╚══════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═══╝

    ███╗   ███╗ ██████╗ ███╗   ██╗██████╗ 
    ████╗ ████║██╔═══██╗████╗  ██║██╔═══██╗
    ██╔████╔██║██║   ██║██╔██╗ ██║██║   ██║
    ██║╚██╔╝██║██║   ██║██║╚██╗██║██║   ██║
    ██║ ╚═╝ ██║╚██████╔╝██║ ╚████║╚██████╔╝
    ╚═╝     ╚═╝ ╚═════╝ ╚═╝  ╚═══╝ ╚═════╝ 
    """
        print(banner)

    @staticmethod
    def print_startup_banner():
        """打印启动横幅（banner + 祈福），在日志系统初始化后调用"""
        BannerApplicationRunner.print_banner()

    @staticmethod
    def print_doc(
        *,
        version: str = "1.0.0",
        auther: str = "渡山",
        host: str = "127.0.0.1",
        port: int = 48080,
    ):
        """打印文档信息"""
        doc = f"""
    Application Version: {version}
    Author: {auther}
    Docs:  http://{host}:{port}/docs
    Redoc:  http://{host}:{port}/redoc

    点击以下地址访问服务：
    ->  http://{host}:{port}/
    """
        print(doc)

    @staticmethod
    def print_module_status(enabled_modules: list[str], disabled_modules: list[str]):
        """打印模块加载状态"""
        if enabled_modules:
            print("\n    已启用的模块:")
            for module_name in enabled_modules:
                print(f"    [✓] {module_name} 模块已启用")

        if disabled_modules:
            print("\n    未启用的模块:")
            for module_name in disabled_modules:
                print(
                    f"    [✗] {module_name} 模块未启用，请检查模块是否存在并启用。\n"
                    f"    参考文档: https://www.sdzymk.cn/archives/{module_name}"
                )

    @staticmethod
    def print_startup_complete(
        *,
        version: str = "1.0.0",
        auther: str = "渡山",
        host: str = "127.0.0.1",
        port: int = 48080,
        enabled_modules: list[str] = None,
        disabled_modules: list[str] = None,
    ):
        """打印启动完成信息（模块状态 + 文档），在所有组件初始化完成后调用"""
        BannerApplicationRunner.print_module_status(
            enabled_modules or [], disabled_modules or []
        )
        BannerApplicationRunner.print_doc(
            version=version, auther=auther, host=host, port=port
        )
