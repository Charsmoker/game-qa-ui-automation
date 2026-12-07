#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""pytest 全局夹具。

设计要点：
- pytest_configure：最早加载配置 + 初始化日志（连"没选中用例"的情况也能记日志）
- settings：会话级，把已加载的配置注入给用例
- device：会话级，连接小程序窗口；环境问题用 pytest.exit(returncode=2) 终止，
          这样 CI 仍能区分"环境没准备好"和"用例失败"
- out_dir：函数级，保证每条用例都有可写的截图目录
- pytest_sessionfinish：把退出码和总耗时写进日志
"""

import logging
import time
import base64
import shutil

import pytest

from pathlib import Path

from airtest.core.api import auto_setup, snapshot

from src.config.dictConfig import init_logger
from src.config.settings import load_setting
from src.device import connect_mini_program
from src.errors import ConfigError, EnvError
from src.paths import ROOT

LOG_FILENAME = "UIAutoMation.log"
FAIL_SHOT_DIR = ROOT / "reports" / "failures"

logger = logging.getLogger(__name__)

# 会话开始时间，供 pytest_sessionfinish 算总耗时
_session_start: float | None = None

# pytest_configure 里加载好的配置，供夹具与报告头复用
_settings = None


def pytest_configure(config):
    """最早期的初始化：校验配置 + 初始化日志。

    放在这里而不是夹具里，是为了让"一条用例都没选中"（exit 5）
    或"配置就错了"（exit 2）时，日志和提示同样可靠。
    """
    global _settings
    try:
        _settings = load_setting()
    except ConfigError as e:
        pytest.exit(f"[配置错误] {e}", returncode=2)

    init_logger(_settings.paths.running_log_dir / LOG_FILENAME, _settings.logging)
    logger.info(
        "会话开始，生效配置: keyword=%s timeout=%s output=%s",
        _settings.device.keyword,
        _settings.device.timeout,
        _settings.paths.output_dir,
    )


@pytest.fixture(scope="session")
def settings():
    """配置已在 pytest_configure 里加载，这里只做注入。"""
    return _settings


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
    logger.info("释放设备 hwnd=%s", hwnd)


@pytest.fixture
def out_dir(settings):
    """截图输出目录（来自配置，幂等创建）。"""
    d = settings.paths.output_dir
    d.mkdir(parents=True, exist_ok=True)
    return d


def pytest_report_header(config):
    """在 pytest 头部多打印几行，跑的时候一眼看到用的是哪份配置。"""
    if _settings is None:
        return []
    return [
        f"device.keyword = {_settings.device.keyword}",
        f"device.timeout = {_settings.device.timeout}s",
        f"output_dir     = {_settings.paths.output_dir}",
    ]


def pytest_sessionstart(session):
    """记录会话开始时间，供 sessionfinish 算总耗时。"""
    global _session_start
    shutil.rmtree(FAIL_SHOT_DIR, ignore_errors=True)
    _session_start = time.perf_counter()


def pytest_sessionfinish(session, exitstatus):
    """会话结束：把退出码和总耗时写进日志。

    和之前的 run.py 行为保持一致，方便事后翻日志回答
    "这次跑完是几、花了多久"。
    """
    if _session_start is None:
        return
    logger.info(
        "会话结束：退出码=%s，总耗时 %.2fs",
        int(exitstatus),
        time.perf_counter() - _session_start,
    )


def _save_failure_screenshot(item: pytest.Item) -> Path | None:
    path = FAIL_SHOT_DIR / f"{item.name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)

    # 首选：Airtest 设备截图（文件写到 path；返回值是 dict，不要拿它当路径）
    try:
        snapshot(filename=str(path))
        if path.exists():
            logger.debug("Airtest 截图成功：%s", path)
            return path
    except Exception:
        logger.debug("Airtest 截图失败，退到全屏截图", exc_info=True)

    # 兜底：全屏
    try:
        from PIL import ImageGrab
        ImageGrab.grab().save(path)
        if path.exists():
            logger.debug("全屏截图成功：%s", path)
            return path
    except Exception:
        logger.debug("全屏截图失败，本次不附截图", exc_info=True)
    
    return None     # 所有路径都没拿到图 → None


def _failure_log_text(report):
    parts = [report.longreprtext] if report.longreprtext else []
    if report.caplog:
        parts.append("--- captured log ---\n" + report.caplog)
    return "\n\n".join(parts) or "(no log)"


@pytest.hookimpl(hookwrapper=True, trylast=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:     # 只处理"用例阶段"的失败
        return

    png = _save_failure_screenshot(item)        # Airtest 设备截图，失败时退到全屏
    log_text = _failure_log_text(report)  # 本次用例的 caplog + 断言差异

    report.extras = getattr(report, "extras", [])
    try:
        from pytest_html import extras
        if png:
            content = base64.b64encode(Path(png).read_bytes()).decode("utf-8")
            report.extras.append(extras.image(content, name="失败截图"))
        report.extras.append(extras.text(log_text, name="失败日志"))
    except ImportError:     # 没装 pytest-html 时降级
        report.sections.append(("失败日志", log_text))