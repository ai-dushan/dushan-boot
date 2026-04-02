"""
Forge L0 Lint — 安全规则（5 条）
=================================
职责：检测硬编码敏感信息、SQL 注入、危险函数、日志泄露
依赖：_base.py
被调用：forge_lint.py / 独立运行 python lint_security.py {目录}
"""

from __future__ import annotations

import ast
import re

from _base import Issue, RuleBase, Severity, run_standalone


class HardcodedSecretRule(RuleBase):
    """SEC-1: 硬编码敏感信息"""

    rule_id = "SEC-1"
    severity = Severity.ERROR

    _PATTERNS = [
        (
            re.compile(
                r"""(?:password|passwd|secret|api_key|api_secret|token|access_key)\s*[=:]\s*['"f]""",
                re.I,
            ),
            "疑似硬编码敏感信息",
        ),
        (re.compile(r"""['"]sk-[a-zA-Z0-9]{20,}['"]"""), "疑似硬编码 OpenAI API Key"),
        (re.compile(r"""['"]ghp_[a-zA-Z0-9]{36,}['"]"""), "疑似硬编码 GitHub Token"),
    ]

    def check(self, path, content, tree):
        issues = []
        for i, line in enumerate(content.split("\n"), 1):
            stripped = line.strip()
            if stripped.startswith("#"):
                continue
            for pattern, msg in self._PATTERNS:
                if pattern.search(line):
                    issues.append(
                        Issue(
                            self.rule_id,
                            self.severity,
                            str(path),
                            i,
                            msg,
                            "使用环境变量或配置中心管理",
                        )
                    )
                    break
        return issues


class SQLInjectionRule(RuleBase):
    """SEC-2: f-string SQL 拼接"""

    rule_id = "SEC-2"
    severity = Severity.ERROR
    _SQL_KW = frozenset(
        {"SELECT", "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE"}
    )

    def check(self, path, content, tree):
        if not tree:
            return []
        issues = []
        lines = content.split("\n")
        for node in ast.walk(tree):
            if isinstance(node, ast.JoinedStr):
                line_content = (
                    lines[node.lineno - 1] if node.lineno <= len(lines) else ""
                )
                upper = line_content.upper()
                if any(kw in upper for kw in self._SQL_KW):
                    issues.append(
                        Issue(
                            self.rule_id,
                            self.severity,
                            str(path),
                            node.lineno,
                            "f-string SQL 拼接（注入风险）",
                            "使用参数化查询",
                        )
                    )
        return issues


class DangerousCallRule(RuleBase):
    """SEC-3: 危险函数调用"""

    rule_id = "SEC-3"
    severity = Severity.ERROR
    _DANGEROUS = frozenset({"eval", "exec", "compile", "__import__"})

    def check(self, path, content, tree):
        if not tree:
            return []
        issues = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                name = ""
                if isinstance(node.func, ast.Name):
                    name = node.func.id
                if name in self._DANGEROUS:
                    issues.append(
                        Issue(
                            self.rule_id,
                            self.severity,
                            str(path),
                            node.lineno,
                            f"危险函数调用: {name}()",
                            "禁止使用，改用安全替代方案",
                        )
                    )
        return issues


class LogSensitiveRule(RuleBase):
    """SEC-4: 日志中泄露敏感变量"""

    rule_id = "SEC-4"
    _RE = re.compile(
        r"""(?:logger|log)\.\w+\(.*?(?:password|token|secret|api_key|credential)""",
        re.I,
    )

    def check(self, path, content, tree):
        issues = []
        for i, line in enumerate(content.split("\n"), 1):
            if self._RE.search(line):
                issues.append(
                    Issue(
                        self.rule_id,
                        self.severity,
                        str(path),
                        i,
                        "日志中可能包含敏感信息",
                        "敏感信息必须脱敏后输出",
                    )
                )
        return issues


class OsSystemRule(RuleBase):
    """SEC-5: os.system() 命令注入"""

    rule_id = "SEC-5"

    def check(self, path, content, tree):
        if not tree:
            return []
        issues = []
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "system"
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "os"
            ):
                issues.append(
                    Issue(
                        self.rule_id,
                        self.severity,
                        str(path),
                        node.lineno,
                        "os.system() 存在命令注入风险",
                        "使用 subprocess.run(cmd, shell=False)",
                    )
                )
        return issues


SECURITY_RULES: list[RuleBase] = [
    HardcodedSecretRule(),
    SQLInjectionRule(),
    DangerousCallRule(),
    LogSensitiveRule(),
    OsSystemRule(),
]

if __name__ == "__main__":
    run_standalone(SECURITY_RULES, "lint-security")
