#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""模板资产静态检查。

这类用例不连设备、秒级跑完，能在 UI 流程开始之前就发现
"模板改名/漏提交/文件为空"这种低级但高频的问题。
"""

from pathlib import Path

import pytest

from src.flows.flow_mall import TPL


@pytest.mark.parametrize("name", sorted(TPL))
def test_template_exists(name: str) -> None:
    path = Path(TPL[name].filename)

    assert path.is_file(), f"模板文件缺失：{name} -> {path}"
    assert path.stat().st_size > 0, f"模板文件为空：{name} -> {path}"

