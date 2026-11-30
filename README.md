# game-qa-ui-automation

微信小程序「军棋」商城购买的 UI 自动化冒烟。

## 环境

Python >= 3.11，Windows（依赖 pywinauto 找窗口）

```powershell
uv sync
```

## 配置

首次运行前复制配置模板：

```powershell
Copy-Item config.example.yaml config.yaml
```

`config.yaml` 不进版本库，按需修改；字段说明见 `config.example.yaml` 注释。

## 运行

先打开小程序窗口，然后在项目根目录执行：

```powershell
uv run pytest -v
uv run pytest -v -s          # -s：实时看到日志（默认 pytest 会捕获输出，日志只进文件）
```

只跑某一类用例：

```powershell
uv run pytest -m smoke        # 环境自检（秒级）
uv run pytest -m e2e          # 端到端业务流程
uv run pytest -k mall         # 名字含 mall 的用例
uv run pytest --lf            # 只重跑上次失败的
```

也可以走根目录的 `run.py`（等价于 `pytest tests`，方便记不住参数时用）：

```powershell
uv run python run.py
uv run python run.py -k mall
```

> CI 环境建议设置 `PYTHONUTF8=1`，否则中文日志在控制台可能乱码。

## CI

静态检查与 UI 用例分两步跑，先跑不需要小程序窗口的静态检查，再跑全量：

```powershell
uv run pytest -m "not smoke and not e2e" -q   # 静态：模板资产检查，没窗口也能过
uv run pytest -q                              # 全量：静态 + UI
```

分开的理由：窗口没开时设备夹具会 `pytest.exit(returncode=2)` 中止会话，
如果和静态检查放在同一次运行里，8 条模板检查还没开始就被"连坐"跳过了。

## 退出码

沿用 pytest 约定：

- 0 = 全部通过
- 1 = 有用例失败
- 2 = 环境未就绪（窗口没开、设备掉线）或配置缺失/非法
- 5 = 没有收集到用例

环境问题会以 `pytest.exit(returncode=2)` 的方式中止会话，所以 CI 里看到 2
应该去检查环境，看到 1 才是功能或脚本的问题。

## 结构

- `conftest.py`：pytest 全局夹具（配置、日志、设备、截图目录）
- `tests/test_templates.py`：模板资产静态检查（不连设备）
- `tests/test_mall.py`：环境自检 + 端到端购买流程
- `run.py`（根目录）：统一入口，等价于 `pytest tests`
- `src/device/window.py`：连接微信小程序窗口
- `src/flows/flow_mall.py`：商城购买业务流程与检查点
- `src/common/step.py`：业务步骤计时与日志
- `src/config/`：配置加载与日志配置
- `src/paths.py`：集中管理项目路径
- `src/errors.py`：错误类型
- `ResultScreenshot`：截图输出
