#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# @FileName  :test_demo.py
# @Time      :2026/12/07 22:44:07
# @Author    :Lucas


import os
import pytest


@pytest.mark.demo
def test_demo_failure(device, out_dir):
    if not os.environ.get("UIAUTO_DEMO_FAILURE"):
        pytest.skip("设置 UIAUTO_DEMO_FAILURE=1 才跑")
    assert 1 == 2, "演示：断言失败时报告里要有截图和日志"