#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""统一入口：预检配置后交给 pytest 执行用例。

用法：
    uv run python -m src.run              # 跑全部用例
    uv run python -m src.run -k mall      # 参数透传给 pytest
    uv run pytest -v                      # 也可以直接调 pytest

退出码沿用 pytest 约定：
    0 = 全部通过
    1 = 有用例失败
    2 = 环境未就绪 / 配置非法 / 被中断
    5 = 没有收集到用例
"""

import sys

import pytest

from src.config.settings import load_setting
from src.errors import ConfigError


def main(argv: list[str] | None = None) -> int:
    # 配置必须在 pytest 启动前先验一遍，坏配置直接给友好提示，不吐 traceback
    try:
        load_setting()
    except ConfigError as e:
        print(f"[配置错误] {e}", file=sys.stderr)
        return 2

    args = list(argv) if argv is not None else []
    return int(pytest.main(["tests", *args]))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
