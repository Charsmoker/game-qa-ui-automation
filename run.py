#!/usr/bin/env python3

"""统一入口：转交 pytest 执行用例。

配置校验、日志初始化在 conftest.py 的 pytest_configure 里完成，
所以这里和直接跑 `pytest` 的行为完全一致，只是固定从 tests 目录开始。

要求 Python 3.10+（用了 list[str] | None 类型标注）。

用法（在项目根目录执行）：
    uv run python run.py                  # 跑全部用例
    uv run python run.py -k mall          # 参数透传给 pytest
    uv run python run.py --collect-only   # 只看用例清单

退出码沿用 pytest 约定：
    0 = 全部通过
    1 = 有用例失败
    2 = 配置非法 / 环境未就绪 / 被中断
    5 = 没有收集到用例
"""

import sys
from pathlib import Path

import pytest

# 项目根目录（本文件所在目录），据此定位 tests，避免依赖当前工作目录
ROOT = Path(__file__).resolve().parent


def main(argv: list[str] | None = None) -> int:
    """运行 tests 目录下的用例，返回 pytest 退出码。"""
    args = list(argv) if argv is not None else []
    return int(pytest.main([str(ROOT / "tests"), *args]))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
