"""
Forge L0 Lint — 统一入口（零依赖、零 Token）
==============================================
职责：编排规则组的统一 CLI 入口
依赖：_base.py + lint_*.py（同目录）
被调用：终端 / IDE / CI

规则清单（25 条 / 4 组）
─────────────────────────
[global]   全局规则 — 14 条
[layer]    分层规则 — 5 条
[model]    模型规则 — 1 条
[security] 安全规则 — 5 条
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from _base import (
    Issue,
    RuleBase,
    Severity,
    check_directory,
    check_files,
    get_git_changed_files,
    report_json,
    report_markdown,
    report_stats,
    report_summary,
)
from lint_global import GLOBAL_RULES
from lint_layer import LAYER_RULES
from lint_security import SECURITY_RULES

RULE_CATEGORIES: dict[str, list[RuleBase]] = {
    "global": GLOBAL_RULES,
    "layer": LAYER_RULES,
    "security": SECURITY_RULES,
}

ALL_RULES: list[RuleBase] = GLOBAL_RULES + LAYER_RULES + SECURITY_RULES


def main():
    parser = argparse.ArgumentParser(
        prog="forge-lint",
        description="Forge L0 代码规范检查",
        epilog="""
用法示例:
  python forge_lint.py ../../../module_demo/          # 扫描模块目录
  python forge_lint.py a.py b.py                      # 扫描指定文件
  python forge_lint.py . --category layer             # 只跑分层规则
  python forge_lint.py . --git-diff                   # 只扫描 Git 变更文件
  python forge_lint.py . --severity error             # 只显示 ERROR
  python forge_lint.py . --rule G-8 --format markdown # 单条规则
  python forge_lint.py --list-rules                   # 列出所有规则
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "target", nargs="*", default=["."], help="目录或文件（支持多个）"
    )
    parser.add_argument(
        "--format", choices=["json", "markdown", "summary", "stats"], default="summary"
    )
    parser.add_argument(
        "--category", "-c", choices=list(RULE_CATEGORIES.keys()), help="规则分类"
    )
    parser.add_argument("--rule", "-r", help="只运行指定规则 (如 G-8)")
    parser.add_argument(
        "--severity", "-s", choices=["error", "warning", "info"], help="只显示指定级别"
    )
    parser.add_argument(
        "--git-diff", "-g", action="store_true", help="只扫描 Git 变更文件"
    )
    parser.add_argument("--list-rules", "-l", action="store_true", help="列出所有规则")
    args = parser.parse_args()

    if args.list_rules:
        for cat, cat_rules in RULE_CATEGORIES.items():
            print(f"\n[{cat}]")
            for r in cat_rules:
                print(
                    f"  {r.rule_id:8s} ({r.severity.value:7s})  {r.__class__.__name__}"
                )
        print(f"\n共 {len(ALL_RULES)} 条规则")
        return

    if args.category:
        rules = RULE_CATEGORIES[args.category]
    elif args.rule:
        rules = [r for r in ALL_RULES if r.rule_id == args.rule]
        if not rules:
            print(f"未找到规则: {args.rule}", file=sys.stderr)
            sys.exit(1)
    else:
        rules = ALL_RULES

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


if __name__ == "__main__":
    main()
