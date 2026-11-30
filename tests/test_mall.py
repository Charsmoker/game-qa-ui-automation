#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""商城购买冒烟用例。

用例之间是独立的：
- test_window_available 只确认环境
- test_mall_purchase 跑完整业务流程
两者都通过 session 级 device 夹具复用同一个窗口连接，不会重复连。
"""

import pytest

from src.flows import SHOT_FILES, buy_in_mall


@pytest.mark.smoke
def test_window_available(device) -> None:
    """环境自检：能连上小程序窗口。"""
    assert device, "未连接到小程序窗口"


@pytest.mark.e2e
def test_mall_purchase(device, out_dir) -> None:
    """端到端：进入商城 -> 商品详情 -> 背包页签 -> 返回首页。"""
    buy_in_mall(out_dir)

    for shot in SHOT_FILES:
        path = out_dir / shot
        assert path.is_file(), f"流程结束但缺少过程截图：{shot}（目录：{out_dir}）"
