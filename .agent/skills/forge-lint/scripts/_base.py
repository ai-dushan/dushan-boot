"""
Forge L0 Lint — 公共基础模块
=============================
职责：Severity/Issue/RuleBase 数据类 + 文件检查/目录扫描/报告输出 + CLI 工具
依赖：Python 3.12+ 标准库
被调用：lint_global.py / lint_layer.py / lint_security.py / forge_lint.py
"""

from __future__ import annotations

import argparse
import ast
import json
import sys
import time
from dataclasses import asdict, dataclass
from enum import Enum
from pathlib import Path


class Severity(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass
class Issue:
    rule_id: str
    severity: Severity
    file_path: str
    line: int
    message: str
    suggestion: str = ""


class RuleBase:
    """规则基类"""

    rule_id: str = ""
    severity: Severity = Severity.WARNING
    applies_to: str = "*.py"

    def check(self, path: Path, content: str, tree: ast.Module | None) -> list[Issue]:
        raise NotImplementedError


DEFAULT_EXCLUDES = [
    "__pycache__",
    ".venv",
    ".git",
    ".ruff_cache",
    "node_modules",
    ".mypy_cache",
    ".pytest_cache",
    ".agent",
]


def check_file(path: Path, content: str, rules: list[RuleBase]) -> list[Issue]:
    """检查单个文件"""
    applicable = [r for r in rules if path.match(r.applies_to)]
    if not applicable:
        return []
    tree: ast.Module | None = None
    if path.suffix == ".py":
        try:
            tree = ast.parse(content, filename=str(path))
        except SyntaxError:
            return []
    issues: list[Issue] = []
    for rule in applicable:
        try:
            issues.extend(rule.check(path, content, tree))
        except Exception:
            continue
    return issues


def check_files(
    file_paths: list[Path],
    rules: list[RuleBase],
    base_dir: Path | None = None,
    excludes: list[str] | None = None,
) -> tuple[list[Issue], int]:
    """检查指定的文件列表"""
    excludes = excludes or DEFAULT_EXCLUDES
    all_issues: list[Issue] = []
    file_count = 0
    for f in file_paths:
        if not f.exists() or f.suffix != ".py":
            continue
        if any(ex in str(f) for ex in excludes):
            continue
        try:
            content = f.read_text(encoding="utf-8")
        except Exception:
            continue
        issues = check_file(f, content, rules)
        if base_dir:
            try:
                rel = str(f.relative_to(base_dir)).replace("\\", "/")
            except ValueError:
                rel = f.name
        else:
            rel = f.name
        for i in issues:
            i.file_path = rel
        all_issues.extend(issues)
        file_count += 1
    return all_issues, file_count


def check_directory(
    dir_path: Path,
    rules: list[RuleBase],
    excludes: list[str] | None = None,
) -> tuple[list[Issue], int]:
    """扫描目录"""
    excludes = excludes or DEFAULT_EXCLUDES
    dir_path = dir_path.resolve()
    files = sorted(dir_path.rglob("*.py"))
    return check_files(files, rules, base_dir=dir_path, excludes=excludes)


def get_git_changed_files(repo_dir: Path) -> list[Path]:
    """获取 Git 工作区变更的 .py 文件"""
    import subprocess

    try:
        result = subprocess.run(
            ["git", "diff", "--name-only", "--diff-filter=ACMR", "HEAD"],
            cwd=str(repo_dir),
            capture_output=True,
            text=True,
            timeout=10,
        )
        staged = subprocess.run(
            ["git", "diff", "--name-only", "--cached", "--diff-filter=ACMR"],
            cwd=str(repo_dir),
            capture_output=True,
            text=True,
            timeout=10,
        )
        untracked = subprocess.run(
            ["git", "ls-files", "--others", "--exclude-standard"],
            cwd=str(repo_dir),
            capture_output=True,
            text=True,
            timeout=10,
        )
        files = set()
        for output in (result.stdout, staged.stdout, untracked.stdout):
            for line in output.strip().split("\n"):
                line = line.strip()
                if line and line.endswith(".py"):
                    files.add(repo_dir / line)
        return sorted(files)
    except Exception:
        return []


def report_json(
    issues: list[Issue], target: str, rules: list[RuleBase], fc: int, elapsed: float
) -> str:
    by_rule: dict[str, int] = {}
    for i in issues:
        by_rule[i.rule_id] = by_rule.setdefault(i.rule_id, 0) + 1
    return json.dumps(
        {
            "target": target,
            "files_scanned": fc,
            "rules_loaded": len(rules),
            "elapsed_seconds": round(elapsed, 3),
            "total_issues": len(issues),
            "by_severity": {
                s: sum(1 for i in issues if i.severity.value == s)
                for s in ("error", "warning", "info")
            },
            "by_rule": dict(sorted(by_rule.items(), key=lambda x: -x[1])),
            "issues": [asdict(i) for i in issues],
        },
        ensure_ascii=False,
        indent=2,
        default=str,
    )


def report_summary(issues: list[Issue], target: str, fc: int, elapsed: float) -> str:
    e = sum(1 for i in issues if i.severity == Severity.ERROR)
    w = sum(1 for i in issues if i.severity == Severity.WARNING)
    n = sum(1 for i in issues if i.severity == Severity.INFO)
    return f"Forge Lint: {len(issues)} issues ({e}E/{w}W/{n}I) in {fc} files, {elapsed:.2f}s"


def report_stats(issues: list[Issue], rules: list[RuleBase]) -> str:
    by_rule: dict[str, int] = {}
    for i in issues:
        by_rule[i.rule_id] = by_rule.setdefault(i.rule_id, 0) + 1
    lines = [f"rules_loaded: {len(rules)}"]
    for r in rules:
        lines.append(f"  {r.rule_id} ({r.severity.value}): {r.__class__.__name__}")
    lines.append("")
    for k, v in sorted(by_rule.items(), key=lambda x: -x[1]):
        lines.append(f"  {k}: {v}")
    return "\n".join(lines)


def report_markdown(
    issues: list[Issue], target: str, rules: list[RuleBase], fc: int, elapsed: float
) -> str:
    e = sum(1 for i in issues if i.severity == Severity.ERROR)
    w = sum(1 for i in issues if i.severity == Severity.WARNING)
    n = sum(1 for i in issues if i.severity == Severity.INFO)
    by_rule: dict[str, int] = {}
    for i in issues:
        by_rule[i.rule_id] = by_rule.setdefault(i.rule_id, 0) + 1
    lines = [
        "# Forge Lint 报告",
        "",
        f"- **目标**: `{target}`",
        f"- **文件数**: {fc}",
        f"- **规则数**: {len(rules)}",
        f"- **耗时**: {elapsed:.2f}s",
        f"- **问题数**: {len(issues)} ({e}E/{w}W/{n}I)",
        "",
        "## 按规则汇总",
        "",
        "| 规则 | 数量 | 严重度 |",
        "|------|:----:|--------|",
    ]
    for k, v in sorted(by_rule.items(), key=lambda x: -x[1]):
        sev = next((i.severity.value for i in issues if i.rule_id == k), "warning")
        lines.append(f"| {k} | {v} | {sev} |")
    lines += [
        "",
        "## 问题明细（前 50 条）",
        "",
        "| # | 规则 | 文件 | 行 | 描述 |",
        "|---|------|------|:--:|------|",
    ]
    for idx, i in enumerate(issues[:50], 1):
        lines.append(
            f"| {idx} | {i.rule_id} | {i.file_path} | {i.line} | {i.message} |"
        )
    if len(issues) > 50:
        lines.append(f"\n> ⚠ 仅显示前 50 条，共 {len(issues)} 条")
    return "\n".join(lines)


def run_standalone(rules: list[RuleBase], script_name: str = "lint") -> None:
    """供各 lint_*.py 独立运行时调用的 CLI 入口"""
    parser = argparse.ArgumentParser(
        prog=script_name, description=f"Forge Lint — {script_name}"
    )
    parser.add_argument("target", nargs="*", default=["."], help="目录或文件")
    parser.add_argument(
        "--format", choices=["json", "markdown", "summary", "stats"], default="summary"
    )
    parser.add_argument("--rule", "-r", help="只运行指定规则")
    parser.add_argument(
        "--severity", "-s", choices=["error", "warning", "info"], help="只显示指定级别"
    )
    parser.add_argument(
        "--git-diff", "-g", action="store_true", help="只扫描 Git 变更文件"
    )
    args = parser.parse_args()

    if args.rule:
        rules = [r for r in rules if r.rule_id == args.rule]

    start = time.perf_counter()
    all_issues: list[Issue] = []
    total_files = 0

    if args.git_diff:
        repo_dir = Path(args.target[0]).resolve()
        if repo_dir.is_file():
            repo_dir = repo_dir.parent
        changed = get_git_changed_files(repo_dir)
        if not changed:
            print("Git 工作区无变更的 .py 文件")
            return
        issues, fc = check_files(changed, rules, base_dir=repo_dir)
        all_issues.extend(issues)
        total_files += fc
        target_str = f"git-diff ({len(changed)} files)"
    else:
        parts = []
        for t in args.target:
            p = Path(t).resolve()
            if not p.exists():
                print(f"跳过: {t}", file=sys.stderr)
                continue
            if p.is_file():
                issues, fc = check_files([p], rules)
            else:
                issues, fc = check_directory(p, rules)
            all_issues.extend(issues)
            total_files += fc
            parts.append(str(p))
        target_str = ", ".join(parts) if parts else "."

    elapsed = time.perf_counter() - start

    if args.severity:
        all_issues = [i for i in all_issues if i.severity.value == args.severity]

    if args.format == "json":
        print(report_json(all_issues, target_str, rules, total_files, elapsed))
    elif args.format == "markdown":
        print(report_markdown(all_issues, target_str, rules, total_files, elapsed))
    elif args.format == "stats":
        print(report_stats(all_issues, rules))
    else:
        print(report_summary(all_issues, target_str, total_files, elapsed))

    if any(i.severity == Severity.ERROR for i in all_issues):
        sys.exit(1)
