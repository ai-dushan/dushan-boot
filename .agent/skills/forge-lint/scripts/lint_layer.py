"""
Forge L0 Lint — 分层规则（5 条）+ 模型规则（1 条）
====================================================
职责：检查 Controller/Service 各层的导入和使用规范 + DO 继承
依赖：_base.py
被调用：forge_lint.py / 独立运行 python lint_layer.py {目录}
"""

from __future__ import annotations

import ast
from pathlib import Path

from _base import Issue, RuleBase, Severity, run_standalone


def _layer_of(path: Path) -> str:
    parts = str(path).replace("\\", "/").lower()
    if "controller/" in parts:
        return "controller"
    if "/service/" in parts and "controller" not in parts:
        return "service"
    if "mapper" in parts:
        return "mapper"
    return ""


class ControllerImportMapperRule(RuleBase):
    rule_id = "C-2"
    severity = Severity.ERROR

    def check(self, path, content, tree):
        if _layer_of(path) != "controller" or not tree:
            return []
        issues = []
        for n in ast.walk(tree):
            if (
                isinstance(n, ast.ImportFrom)
                and n.module
                and "mapper" in n.module.lower()
                and "base_mapper" not in n.module.lower()
            ):
                issues.append(
                    Issue(
                        self.rule_id,
                        self.severity,
                        str(path),
                        n.lineno,
                        f"Controller 直接导入 Mapper: {n.module}",
                        "只能调 Service",
                    )
                )
        return issues


class ControllerTryExceptRule(RuleBase):
    rule_id = "C-5"

    def check(self, path, content, tree):
        if _layer_of(path) != "controller" or not tree:
            return []
        return [
            Issue(
                self.rule_id,
                self.severity,
                str(path),
                n.lineno,
                "Controller 中使用 try-except",
                "由全局异常处理器处理",
            )
            for n in ast.walk(tree)
            if isinstance(n, ast.Try)
        ]


class ServiceImportRequestRule(RuleBase):
    rule_id = "S-9"
    severity = Severity.ERROR
    _HTTP = frozenset(
        {"Request", "Response", "HTTPException", "StreamingResponse", "JSONResponse"}
    )

    def check(self, path, content, tree):
        if _layer_of(path) != "service" or not tree:
            return []
        issues = []
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom):
                for a in n.names:
                    if (a.asname or a.name) in self._HTTP:
                        issues.append(
                            Issue(
                                self.rule_id,
                                self.severity,
                                str(path),
                                n.lineno,
                                f"Service 导入 HTTP 类型: {a.name}",
                                "HTTP 逻辑在 Controller",
                            )
                        )
        return issues


class ServiceLoggerRule(RuleBase):
    rule_id = "S-15"

    def check(self, path, content, tree):
        if _layer_of(path) != "service" or not tree or "_impl" not in path.stem:
            return []
        issues = []
        for n in ast.walk(tree):
            if isinstance(n, ast.Assign):
                for t in n.targets:
                    if isinstance(t, ast.Name) and "log" in t.id.lower():
                        issues.append(
                            Issue(
                                self.rule_id,
                                self.severity,
                                str(path),
                                n.lineno,
                                "Service 层定义了 logger",
                                "日志由框架装饰器负责",
                            )
                        )
        return issues


class ServiceDirectDBRule(RuleBase):
    rule_id = "S-3"
    severity = Severity.ERROR
    _METHODS = frozenset({"read", "write", "execute", "scalar"})

    def check(self, path, content, tree):
        if _layer_of(path) != "service" or not tree:
            return []
        issues = []
        for n in ast.walk(tree):
            if (
                isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute)
                and n.func.attr in self._METHODS
                and isinstance(n.func.value, ast.Name)
                and n.func.value.id == "self"
            ):
                issues.append(
                    Issue(
                        self.rule_id,
                        self.severity,
                        str(path),
                        n.lineno,
                        f"Service 直接调用 self.{n.func.attr}()",
                        "走 Mapper",
                    )
                )
        return issues


class DOInheritanceRule(RuleBase):
    rule_id = "DO-1"
    severity = Severity.ERROR

    def check(self, path, content, tree):
        if not tree or not path.name.endswith("_do.py"):
            return []
        issues = []
        valid_bases = frozenset({"BaseDO", "TenantBaseDO"})
        for n in ast.walk(tree):
            if isinstance(n, ast.ClassDef) and n.name.endswith("DO"):
                base_names = set()
                for base in n.bases:
                    if isinstance(base, ast.Name):
                        base_names.add(base.id)
                    elif isinstance(base, ast.Attribute):
                        base_names.add(base.attr)
                if not base_names & valid_bases:
                    issues.append(
                        Issue(
                            self.rule_id,
                            self.severity,
                            str(path),
                            n.lineno,
                            f"DO 类 {n.name} 未继承 BaseDO/TenantBaseDO",
                        )
                    )
        return issues


LAYER_RULES: list[RuleBase] = [
    ControllerImportMapperRule(),
    ControllerTryExceptRule(),
    ServiceImportRequestRule(),
    ServiceLoggerRule(),
    ServiceDirectDBRule(),
    DOInheritanceRule(),
]

if __name__ == "__main__":
    run_standalone(LAYER_RULES, "lint-layer")
