#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""统一入口：转交 pytest 执行用例。

配置校验、日志初始化在 conftest.py 的 pytest_configure 里完成，
所以这里和直接跑 `pytest` 的行为完全一致，只是固定从 tests 目录开始。

用法：
    uv run python -m src.run              # 跑全部用例
    uv run python -m src.run -k mall      # 参数透传给 pytest

退出码沿用 pytest 约定：
    0 = 全部通过
    1 = 有用例失败
    2 = 配置非法 / 环境未就绪 / 被中断
    5 = 没有收集到用例
"""

import sys

import pytest


def main(argv: list[str] | None = None) -> int:
    args = list(argv) if argv is not None else []
    return int(pytest.main(["tests", *args]))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
