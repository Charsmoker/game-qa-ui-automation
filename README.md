# game-qa-ui-automation

微信小程序「军棋」商城购买的 UI 自动化冒烟测试。

技术栈：pytest（执行引擎）+ Airtest（图像识别/动作）+ pywinauto（窗口连接）。

- 运行环境：Windows 10/11
- Python >= 3.11
- 依赖管理：[uv](https://docs.astral.sh/uv/)

## 环境准备

```powershell
uv sync
```

## 配置

首次运行前复制配置模板：

```powershell
Copy-Item config.example.yaml config.yaml
```

- `config.yaml` 不进版本库，按需修改；字段说明见 `config.example.yaml` 注释。
- 主要字段：`device.keyword`（窗口标题关键字）、`device.timeout`（查找窗口超时）、`paths.output_dir`（截图目录）、`logging.*`（日志级别与滚动）。
- 配置缺失或非法时，会话直接以**退出码 2** 中止，并在 stderr 提示具体是哪个字段。

## 运行

先打开微信小程序「军棋」窗口，再在项目根目录执行：

```powershell
uv run pytest -v
uv run pytest -v -s          # -s：实时看到日志（默认 pytest 会捕获输出，日志只进文件）
```

也可以走根目录的 `run.py`（等价于 `pytest tests`，方便记不住参数时用）：

```powershell
uv run python run.py
uv run python run.py -k mall
```

> Windows 控制台中文乱码时设置 `PYTHONUTF8=1`：`$env:PYTHONUTF8=1`。

## 测试标记与常用筛选

| 标记 | 含义 | 是否需要窗口 |
|---|---|---|
| `smoke` | 环境自检（能连上小程序窗口） | 是 |
| `e2e` | 端到端商城购买流程 | 是 |
| `regression` | 静态回归检查（预留，当前用例未打此标记） | 否 |
| `slow` | 耗时较长的用例（>30s，预留） | 视情况 |
| `demo` | 故意失败的演示用例，默认不跑 | 是 |

```powershell
uv run pytest -m smoke                     # 只跑环境自检
uv run pytest -m e2e                       # 只跑端到端流程
uv run pytest -m "not smoke and not e2e"   # 只跑静态检查（无窗口也能过）
uv run pytest -k mall                      # 名字含 mall 的用例
uv run pytest --lf                         # 只重跑上次失败的
uv run pytest --co -q                      # 只收集，不执行
```

> 已开启 `--strict-markers`，标记名写错会直接报错；`addopts` 默认带 `-m "not demo"`，显式写 `-m demo` 可覆盖。

## 报告与失败留证

用例失败时自动留证：

- 截图：`reports/failures/<用例名>.png`（有设备时用 Airtest 截图，无设备时退化为全屏截图）；
- 日志：断言信息 + 捕获日志写入 `reports/assets/*.txt`。

```powershell
# 静态检查报告（无窗口也能跑）
uv run pytest -m "not smoke and not e2e" --html=reports/static.html

# 失败留证演示：故意让 demo 用例失败（需先打开小程序窗口）
$env:UIAUTO_DEMO_FAILURE=1
uv run pytest -m demo --html=reports/demo.html
Get-ChildItem reports\failures        # 应出现 test_demo_failure.png
```

打开报告后：

- 「失败截图」在报告内**直接显示**；
- 「失败日志」是链接，点开才是完整 txt（断言差异 + caplog）。

> 全量通过时不应产生 png/txt；如果有上一次失败的残留，先清空 `reports/` 再判断。

## CI

静态检查与 UI 用例分两步跑，先跑不需要小程序窗口的静态检查，再跑全量：

```powershell
uv run pytest -m "not smoke and not e2e" -q   # 第一步：静态（模板资产检查）
uv run pytest -q                              # 第二步：全量（静态 + UI）
```

分开的理由：窗口没开时设备夹具会 `pytest.exit(returncode=2)` 中止会话，
如果和静态检查放在同一次运行里，静态模板检查还没开始就会被"连坐"跳过。

## 退出码

沿用 pytest 约定：

| 退出码 | 含义 |
|---|---|
| 0 | 全部通过 |
| 1 | 有用例失败（功能或脚本问题） |
| 2 | 环境未就绪（窗口没开、设备掉线）或配置缺失/非法 |
| 3 | pytest 内部错误 |
| 4 | 命令行用法错误 |
| 5 | 没有收集到用例 |

环境问题统一以 `pytest.exit(returncode=2)` 中止会话：CI 里看到 2 先查环境，看到 1 才查用例本身。

## 目录结构

```text
.
├─ conftest.py              # pytest 全局夹具：配置、日志、设备、截图目录、失败留证
├─ run.py                   # 统一入口，等价于 pytest tests
├─ config.example.yaml      # 配置模板（复制为 config.yaml 使用）
├─ pyproject.toml           # 依赖与 pytest 配置
├─ tests/
│  ├─ test_templates.py     # 模板资产静态检查（不连设备）
│  ├─ test_mall.py          # 环境自检 + 端到端购买流程
│  └─ test_demo.py          # 故意失败的演示用例（默认跳过）
├─ src/
│  ├─ paths.py              # 项目路径集中管理
│  ├─ errors.py             # 异常类型
│  ├─ config/               # 配置加载与日志初始化
│  ├─ common/step.py        # 业务步骤计时与日志
│  ├─ device/window.py      # 连接微信小程序窗口
│  └─ flows/flow_mall.py    # 商城购买业务流程与检查点
├─ Screenshot/              # 图像识别模板资产
├─ ResultScreenshot/        # 运行截图输出
├─ RunningLog/              # 运行日志
└─ reports/                 # pytest-html 报告与失败留证（不进库）
```

## 常见问题

- **退出码 2 /「环境未就绪」**：小程序窗口没打开，或窗口标题不含 `device.keyword`；确认 `config.yaml` 的 keyword 与窗口标题一致。
- **报告里截图不显示**：pytest-html 的 image extra 需要 base64 内容；`conftest.py` 已按此处理，不要直接传文件路径。
- **控制台看不到日志**：pytest 默认捕获输出，加 `-s` 运行。
- **中文日志乱码**：设置 `$env:PYTHONUTF8=1` 后再执行。
