#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""pytest 全局夹具。

设计要点：
- settings：会话级，加载配置 + 初始化日志，整个会话只做一次
- device：会话级，连接小程序窗口；环境问题用 pytest.exit(returncode=2) 终止，
          这样 CI 仍能区分"环境没准备好"和"用例失败"
- out_dir：函数级，保证每条用例都有可写的截图目录
"""

import logging

import pytest

from airtest.core.api import auto_setup

from src.config.dictConfig import init_logger
from src.config.settings import load_setting
from src.device import connect_mini_program
from src.errors import EnvError
from src.paths import ROOT

LOG_FILENAME = "UIAutoMation.log"

logger = logging.getLogger(__name__)


@pytest.fixture(scope="session", autouse=True)
def settings():
    """加载并校验 config.yaml，同时初始化日志（整个会话一次）。"""
    s = load_setting()
    init_logger(s.paths.running_log_dir / LOG_FILENAME, s.logging)
    logger.info(
        "会话开始，生效配置: keyword=%s timeout=%s output=%s",
        s.device.keyword,
        s.device.timeout,
        s.paths.output_dir,
    )
    return s


@pytest.fixture(scope="session", autouse=True)
def airtest_runtime():
    """初始化 Airtest 运行环境（脚本基准目录）。

    注意：不连设备，连设备交给 device 夹具，这样纯静态用例也能跑。
    """
    auto_setup(basedir=str(ROOT))
    yield


@pytest.fixture(scope="session")
def device(settings):
    """连接小程序窗口。环境问题直接终止会话，退出码 2。"""
    try:
        hwnd = connect_mini_program(settings.device.keyword, settings.device.timeout)
    except EnvError as e:
        pytest.exit(f"环境未就绪，无法执行 UI 用例：{e}", returncode=2)

    yield hwnd
    logger.info("会话结束，释放设备 hwnd=%s", hwnd)


@pytest.fixture
def out_dir(settings):
    """截图输出目录（来自配置，幂等创建）。"""
    d = settings.paths.output_dir
    d.mkdir(parents=True, exist_ok=True)
    return d


def pytest_report_header(config):
    """在 pytest 头部多打印几行，跑的时候一眼看到用的是哪份配置。"""
    try:
        s = load_setting()
    except Exception as e:  # noqa: BLE001 - 配置坏了也要让 pytest 起得来
        return [f"配置加载失败：{e}"]
    return [
        f"device.keyword = {s.device.keyword}",
        f"device.timeout = {s.device.timeout}s",
        f"output_dir     = {s.paths.output_dir}",
    ]
