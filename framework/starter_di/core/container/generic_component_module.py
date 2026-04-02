from injector import Module, singleton


class GenericComponentModule(Module):
    """
    通用组件绑定模块：替代循环内动态创建 Module 子类（更易调试、更高效）。
    """

    def __init__(self, component_list):
        self._component_list = component_list or []

    def configure(self, binder):
        for interface, impl, scope in self._component_list:
            bind_key = interface if interface is not None else impl
            if scope == "singleton" or scope is singleton:
                binder.bind(bind_key, to=impl, scope=singleton)
            else:
                binder.bind(bind_key, to=impl)
