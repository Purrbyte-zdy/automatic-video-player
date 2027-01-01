# Automatic Video Player

一个使用 Python、Selenium 与 RinUI 编写的桌面播放器。当前 MVP 面向 CCTV“新闻30分”：展示配置中的计划、手动立即播放，并在启用的计划时间窗口内自动启动播放。

## 功能与限制

- RinUI 桌面界面显示配置中的节目、星期、播放时间和启用状态。
- 支持手动播放 CCTV“新闻30分”，也支持按 `schedule.json` 的时间窗口触发。
- Selenium 使用显式等待；失败时有限重试、写入日志并尝试保存浏览器截图。
- 当前仅实现 CCTV“新闻30分”；其他节目类型不会播放。定时配置需直接编辑 JSON，界面暂不提供编辑功能。

## 系统要求

- Windows 10/11（CI 在 Windows 上测试）；源码依赖建议使用 Python 3.12 或 3.13。
- 已安装 Firefox（默认）或在 `settings.json` 中选择 Chrome、Edge、Safari。
- 首次播放需要网络连接。Selenium Manager 会尝试为已安装的浏览器准备对应驱动；若自动管理不可用，请按 Selenium 官方文档配置浏览器和驱动。

## 安装和运行

安装 [uv](https://docs.astral.sh/uv/)，在仓库目录执行：

```shell
uv sync --all-groups
uv run python src/app.py
```

应用启动后在“开始”页点击“立即播放”。“计划”页显示从 `configs/schedule.json` 读取的任务。首次运行会在 `configs/` 创建缺失的默认配置；日志写入 `logs/`，播放失败截图写入 `logs/screenshots/`。

## 配置

`configs/settings.json` 示例：

```json
{
  "browser_name": "Firefox",
  "retry_count": 2
}
```

允许的浏览器为 `Firefox`、`Chrome`、`Edge`、`Safari`；`retry_count` 范围为 1–3。

`configs/schedule.json` 中每个任务使用星期名、节目源、时间窗口和启用状态，例如：

```json
{
  "weekday": "Monday",
  "videoType": "News",
  "subject": "CCTV_xw30f",
  "startTime": [[6, 40], [7, 0]],
  "endTime": [[7, 15], 30],
  "closingMethod": "static",
  "enabled": true
}
```

`startTime` 两个时间值定义允许触发的窗口；跨午夜窗口也受支持。旧配置没有 `enabled` 字段时按启用处理。MVP 自动调度只执行启用的 `News` / `CCTV_xw30f` 任务，每个日期最多触发一次。

## 测试、Lint 和打包

```shell
uv run pytest -q
uv run ruff check .
uv run pyinstaller --noconfirm --clean --windowed --collect-all RinUI \
  --add-data "src/ui/qml:src/ui/qml" --add-data "configs:configs" \
  --name "Automatic Video Player" src/app.py
```

Windows 上 PyInstaller 的 `--add-data` 分隔符使用分号：

```powershell
uv run pyinstaller --noconfirm --clean --windowed --collect-all RinUI `
  --add-data "src/ui/qml;src/ui/qml" --add-data "configs;configs" `
  --name "Automatic Video Player" src/app.py
```

打包后程序将配置和日志保存在可执行文件旁边。GitHub Actions 会在 Windows / Python 3.12、3.13 上运行 pytest、ruff，并构建及执行打包 smoke test。

## 常见问题

- **浏览器没有启动**：确认浏览器已安装、网络可用，并检查 `logs/` 中的错误信息。Selenium Manager 可能需要首次联网下载驱动。
- **配置错误**：应用状态区域会显示配置文件路径和校验错误；修复 JSON 后重启。
- **播放失败或页面超时**：检查 CCTV 页面是否可访问、日志以及 `logs/screenshots/` 中的截图。
- **日志目录不可写**：把程序放到当前用户可写的目录后运行。

## 已知限制

MVP 不支持登录/付费内容、DRM、其他节目源、任务编辑、开机自启或通知。CCTV 页面结构或网络变化可能需要调整显式等待条件。

## 致谢

- [RinUI](https://github.com/RinLit-233-shiroko/Rin-UI/)
- [loguru](https://github.com/Delgan/loguru/)
- [Selenium](https://selenium.dev/)

## License

[GNU General Public License v3.0](LICENSE)
