"""
Forge L0 Lint — 全局规则（14 条）
==================================
职责：文件/方法长度、命名规范、导入规范、docstring、async def 等通用检查
依赖：_base.py
被调用：forge_lint.py / 独立运行 python lint_global.py {目录}
"""

from __future__ import annotations

import ast
import re

from _base import Issue, RuleBase, Severity, run_standalone


def _is_decorator(node, names: set) -> bool:
    if isinstance(node, ast.Name):
        return node.id in names
    if isinstance(node, ast.Attribute):
        return node.attr in names
    if isinstance(node, ast.Call):
        return _is_decorator(node.func, names)
    return False


class FileLengthRule(RuleBase):
    rule_id = "G-2a"

    def check(self, path, content, tree):
        lines = content.count("\n") + 1
        if lines > 500:
            return [
                Issue(
                    self.rule_id,
                    self.severity,
                    str(path),
                    1,
                    f"文件超过 500 行（实际 {lines} 行）",
                    "拆分为多个模块",
                )
            ]
        return []


class MethodLengthRule(RuleBase):
    rule_id = "G-2b"

    def check(self, path, content, tree):
        if not tree:
            return []
        issues = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                length = (node.end_lineno or node.lineno) - node.lineno + 1
                if length > 50:
                    issues.append(
                        Issue(
                            self.rule_id,
                            self.severity,
                            str(path),
                            node.lineno,
                            f"方法 {node.name} 超过 50 行（实际 {length} 行）",
                            "拆分为私有方法",
                        )
                    )
        return issues


class RelativeImportRule(RuleBase):
    rule_id = "G-3"

    def check(self, path, content, tree):
        if not tree:
            return []
        return [
            Issue(
                self.rule_id,
                self.severity,
                str(path),
                n.lineno,
                f"相对导入: from {'.' * n.level}{n.module or ''}",
                "使用完整路径导入",
            )
            for n in ast.walk(tree)
            if isinstance(n, ast.ImportFrom) and n.level and n.level > 0
        ]


class BuiltinTypeRule(RuleBase):
    rule_id = "G-4"
    severity = Severity.INFO
    _DEPRECATED = frozenset({"Optional", "List", "Dict", "Set", "Tuple", "Union"})
    _MAP = {
        "Optional": "X | None",
        "List": "list",
        "Dict": "dict",
        "Set": "set",
        "Tuple": "tuple",
        "Union": "X | Y",
    }

    def check(self, path, content, tree):
        if not tree:
            return []
        issues = []
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom) and n.module == "typing":
                for a in n.names:
                    if a.name in self._DEPRECATED:
                        issues.append(
                            Issue(
                                self.rule_id,
                                self.severity,
                                str(path),
                                n.lineno,
                                f"从 typing 导入 {a.name}",
                                f"用 {self._MAP[a.name]} 替代",
                            )
                        )
        return issues


class DictStrAnyRule(RuleBase):
    rule_id = "G-5"

    def check(self, path, content, tree):
        if not tree:
            return []
        issues = []
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if n.returns and self._is(n.returns):
                    issues.append(
                        Issue(
                            self.rule_id,
                            self.severity,
                            str(path),
                            n.lineno,
                            f"方法 {n.name} 返回 dict[str, Any]",
                            "定义结构化 VO/DTO",
                        )
                    )
                for a in n.args.args:
                    if a.annotation and self._is(a.annotation):
                        issues.append(
                            Issue(
                                self.rule_id,
                                self.severity,
                                str(path),
                                n.lineno,
                                f"参数 {a.arg} 类型为 dict[str, Any]",
                                "定义结构化 VO/DTO",
                            )
                        )
        return issues

    @staticmethod
    def _is(node):
        return (
            isinstance(node, ast.Subscript)
            and isinstance(node.value, ast.Name)
            and node.value.id == "dict"
            and isinstance(node.slice, ast.Tuple)
            and len(node.slice.elts) == 2
            and isinstance(node.slice.elts[0], ast.Name)
            and node.slice.elts[0].id == "str"
            and isinstance(node.slice.elts[1], ast.Name)
            and node.slice.elts[1].id == "Any"
        )


class ExceptRule(RuleBase):
    rule_id = "G-7"

    def check(self, path, content, tree):
        if not tree:
            return []
        issues = []
        for n in ast.walk(tree):
            if isinstance(n, ast.ExceptHandler) and n.type and n.name is None:
                tname = n.type.id if isinstance(n.type, ast.Name) else ""
                if tname in ("Exception", "BaseException", ""):
                    issues.append(
                        Issue(
                            self.rule_id,
                            self.severity,
                            str(path),
                            n.lineno,
                            f"except {tname or '(bare)'} 缺少 as e",
                            "改为 except Exception as e",
                        )
                    )
        return issues


class FileDocstringRule(RuleBase):
    rule_id = "G-8"

    def check(self, path, content, tree):
        if not tree or not content.strip() or path.name == "__init__.py":
            return []
        if not ast.get_docstring(tree):
            return [
                Issue(
                    self.rule_id,
                    self.severity,
                    str(path),
                    1,
                    "文件缺少头部 docstring",
                    "添加包含 Role/Deps/Called-by 的 docstring",
                )
            ]
        return []


class AsyncDefRule(RuleBase):
    rule_id = "G-14"
    _SKIP = frozenset(
        {
            "__init__",
            "__str__",
            "__repr__",
            "__hash__",
            "__eq__",
            "__ne__",
            "__enter__",
            "__exit__",
            "__aenter__",
            "__aexit__",
            "model_post_init",
        }
    )

    def check(self, path, content, tree):
        if not tree:
            return []
        p = str(path).replace("\\", "/").lower()
        if not any(d in p for d in ("service/", "controller/")):
            return []
        issues = []
        for cls in ast.walk(tree):
            if isinstance(cls, ast.ClassDef):
                for item in cls.body:
                    if (
                        isinstance(item, ast.FunctionDef)
                        and not item.name.startswith("_")
                        and item.name not in self._SKIP
                    ):
                        if not any(
                            _is_decorator(
                                d,
                                {
                                    "property",
                                    "staticmethod",
                                    "classmethod",
                                    "validator",
                                    "field_validator",
                                },
                            )
                            for d in item.decorator_list
                        ):
                            issues.append(
                                Issue(
                                    self.rule_id,
                                    self.severity,
                                    str(path),
                                    item.lineno,
                                    f"{cls.name}.{item.name}() 不是 async def",
                                    "改为 async def",
                                )
                            )
        return issues


class MutableClassAttrRule(RuleBase):
    rule_id = "G-34"
    _SAFE_CALLS = frozenset(
        {
            "mapped_column",
            "Column",
            "relationship",
            "Field",
            "Inject",
            "Depends",
            "Query",
            "Path",
            "Body",
            "Header",
            "Cookie",
            "frozenset",
            "tuple",
        }
    )

    def check(self, path, content, tree):
        if not tree:
            return []
        issues = []
        for cls in ast.walk(tree):
            if isinstance(cls, ast.ClassDef):
                for item in cls.body:
                    if not (isinstance(item, ast.AnnAssign) and item.value):
                        continue
                    val = item.value
                    if isinstance(val, ast.Call):
                        func_name = ""
                        if isinstance(val.func, ast.Name):
                            func_name = val.func.id
                        elif isinstance(val.func, ast.Attribute):
                            func_name = val.func.attr
                        if func_name in self._SAFE_CALLS:
                            continue
                    if isinstance(val, (ast.List, ast.Dict, ast.Set, ast.Call)):
                        issues.append(
                            Issue(
                                self.rule_id,
                                self.severity,
                                str(path),
                                item.lineno,
                                f"类 {cls.name} 存在类级别可变属性",
                                "可变状态在 __init__ 中初始化",
                            )
                        )
        return issues


class InitPyRule(RuleBase):
    rule_id = "G-37"

    def check(self, path, content, tree):
        if path.name != "__init__.py" or not tree:
            return []
        for node in ast.iter_child_nodes(tree):
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
                continue
            if isinstance(
                node,
                (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef, ast.Assign),
            ):
                return [
                    Issue(
                        self.rule_id,
                        self.severity,
                        str(path),
                        node.lineno,
                        "__init__.py 包含代码",
                        "Python 3.12+ 使用隐式命名空间包",
                    )
                ]
        return []


class LoggerFstringRule(RuleBase):
    rule_id = "G-LOG"
    _METHODS = frozenset({"debug", "info", "warning", "error", "critical", "exception"})

    def check(self, path, content, tree):
        if not tree:
            return []
        issues = []
        for n in ast.walk(tree):
            if (
                isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute)
                and n.func.attr in self._METHODS
                and n.args
                and isinstance(n.args[0], ast.JoinedStr)
                and isinstance(n.func.value, ast.Name)
                and "log" in n.func.value.id.lower()
            ):
                issues.append(
                    Issue(
                        self.rule_id,
                        self.severity,
                        str(path),
                        n.lineno,
                        f"logger.{n.func.attr}() 使用 f-string",
                        '改为 logger.info("msg %s", var)',
                    )
                )
        return issues


class ClassNameRule(RuleBase):
    rule_id = "G-N1"
    _RE = re.compile(r"^_?[A-Z][a-zA-Z0-9]*$")

    def check(self, path, content, tree):
        if not tree:
            return []
        return [
            Issue(
                self.rule_id,
                self.severity,
                str(path),
                n.lineno,
                f"类名 {n.name} 不符合 PascalCase",
            )
            for n in ast.walk(tree)
            if isinstance(n, ast.ClassDef) and not self._RE.match(n.name)
        ]


class MethodNameRule(RuleBase):
    rule_id = "G-N2"
    _RE = re.compile(r"^_*[a-z][a-z0-9_]*$")

    def check(self, path, content, tree):
        if not tree:
            return []
        return [
            Issue(
                self.rule_id,
                self.severity,
                str(path),
                n.lineno,
                f"方法名 {n.name} 不符合 snake_case",
            )
            for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            and not n.name.startswith("__")
            and not n.name.startswith("test_")
            and not self._RE.match(n.name)
        ]


class FileNameRule(RuleBase):
    rule_id = "G-N3"
    _RE = re.compile(r"^_?[a-z][a-z0-9_]*\.py$")
    _SKIP = frozenset({"conftest.py", "setup.py", "__init__.py", "__main__.py"})

    def check(self, path, content, tree):
        if path.name in self._SKIP:
            return []
        if not self._RE.match(path.name):
            return [
                Issue(
                    self.rule_id,
                    self.severity,
                    str(path),
                    1,
                    f"文件名 {path.name} 不符合 snake_case",
                )
            ]
        return []


GLOBAL_RULES: list[RuleBase] = [
    FileLengthRule(),
    MethodLengthRule(),
    RelativeImportRule(),
    BuiltinTypeRule(),
    DictStrAnyRule(),
    ExceptRule(),
    FileDocstringRule(),
    AsyncDefRule(),
    MutableClassAttrRule(),
    InitPyRule(),
    LoggerFstringRule(),
    ClassNameRule(),
    MethodNameRule(),
    FileNameRule(),
]

if __name__ == "__main__":
    run_standalone(GLOBAL_RULES, "lint-global")
