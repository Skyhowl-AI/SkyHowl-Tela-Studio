# Changelog

## v0.2.7
- 合入 Tela H3 Studio v0.4.12–v0.4.14。推荐引擎 Tela v0.5.20，保留 21:9 和 2.39:1。
- 新增自定义输出尺寸、多模型目录、素材去重、模型就绪检查、硬件监控、洋葱皮对比、切镜、看片写词、提示词手册和色彩迁移。
- 新增 SelfLift、RelayVSR 4×、ControlNet 和方向向量接入。换人和视频重绘支持按源片段保帧，随机种子可回查。

## v0.2.6

- 同步 Tela H3 Studio v0.4.11 工作台更新，加入连续视频、逐镜重抽、尾帧续拍、拆镜导出和拼接。
- 加入 21:9，保留 2.39:1，推荐引擎仍为 Tela v0.5.19。
- 内置 MiniMax H3 写词规范，加入多 LoRA、调度器预设与完整配方回填。
- 合入中文路径、模型库回退、局部重绘和日志滚动修复。拆镜按引擎报告的实际帧数切分。

## 0.2.5

- 合入 Tela H3 Studio v0.4.8，支持独立与串联超分、超分模型管理、实际尺寸记录及故事板保护。
- 同步 RAM 单独限制、溢写目录、res_2s、CUDA 13 和队列设置修复，推荐 Tela v0.5.19。

## 0.2.4

- 合入 Tela H3 Studio v0.4.5 的故事板采样锁定、单镜参考、素材排序、RefMod 管理、自动画幅与模型只读扫描。
- 同步上游 CUDA 选卡、文本编码兼容和下载回退。保留 STS 一键更新与桌面输出目录修复。

## 0.2.3

- 新增 STS 和推荐 Tela 引擎的一键更新，STS 重启后自动接续引擎更新。
- Tela 更新包通过校验后可在安装失败时复用。

## 0.2.2

- 发布故事板双模式、逐镜 RefMod、重绘、采样器、多媒体参考、批量队列与模型管理等 v0.2.1 合入功能。
- 模型管家采用紧凑左右布局，精度卡片优先，硬件摘要单独排列。
- 换人、视频与生图加入 2.39:1，旧作品复用兼容 9:21。
- 修复新手模式两栏布局、硬件状态截断和视频模式标签折行。

## 0.2.1

- 合入 Tela H3 Studio v0.4.3 的故事板双模式、逐镜 RefMod、视频与图片局部重绘、采样器和多媒体参考能力。
- 接入模型管理、批量队列、提示词库、繁体中文、主题与可选局域网 MCP。
- 保留 STS 品牌、画幅、同步对比、更新通道和 Windows 引擎诊断。

## 0.1.9

- 按 NVIDIA 驱动选择官方 Tela Windows 构建，显示候选构建和推荐版本，记录 doctor 自检分项。遇到 Windows 模型文件名编码错误时，隔离 GPU / 媒体自检，生成继续使用已配置的模型目录。
- 支持参考素材拖放上传，新手与专业换人同步「原片防残留柔化」并支持参数复用。
- 多图参考长视频增加单窗保护和剧情分段检查。

## 0.1.8

- 设置支持检查和安装官方 Tela 引擎，支持恢复整合包原引擎。
- Windows 启动使用相对路径，修复任务日志换行和后台中断时的异常堆栈。
- 在 RTX 5090 D 上验证 Tela v0.5.1 有声视频生成。

## 0.1.7

- 改用 GitHub 官方资产 API 下载更新包，避免部分网络下 github.com 附件入口连接超时。
- 更新连接失败提示改为简短中文，技术详情只记录到本地更新日志。

## 0.1.6

- 设置支持立即更新：自动下载、SHA-256 校验、备份、重启并自动刷新页面。
- 更新期间禁止启动生成；生成期间禁止更新。安装或新版启动失败时自动恢复旧版。
- 手动刷新后可继续显示更新进度，配置、模型与作品不在更新文件清单内。

## 0.1.5

- 发布包自带 GitHub 仓库配置，解压后可直接检查 Studio 更新。

- 底部任务栏采用紧凑摘要，宽屏预览与日志并排，小窗口自动纵排。
- 完成后自动折叠明细，失败时展开日志；保留手动展开与收起。
- 限制明细面板高度，预览与日志独立滚动，长任务标题自动换行。

## 0.1.4

- 融合上游 Tela H3 Studio 0.3.7 的真彩预览、素材引用、专业工作区和模型能力。
- 保留 SkyHowl 界面、画幅、配置目录和 GitHub 更新入口。
- 换人模式统一为三列双行，兼顾新手与专业工作区。
- 启动器优先从相邻目录选择 Tela 0.4.27 和便携 Python，也支持手动指定引擎。

## 0.1.3

- 采用橙白黑主色、STS 字标和图标式创作导航。顶栏完整显示显卡、Tela 版本和内存余量。
- 设置增加单行 GitHub 正式版本检查。
- 完整包提供就地更新脚本，备份应用文件，保留配置、作品、模型与引擎。

## 0.1.2 — 开发候选

- 视频生成及换人增加 21:9、9:21，保持精确画幅与 32 像素网格。
- 最近作品用完整构图缩略图，不再按固定横框裁剪。

## 0.1.1 — 开发候选

- 以已验证的 UI 候选为基础，后端记录任务经过时间，底部显示已用及最终总用时。

## 0.2.0 — 2026-12-05

- Adopt SkyHowl Tela Studio as the full application name.
- Streamline the desktop workbench, inspector and task dock.
- Add shared playback and seeking for side-by-side and curtain comparisons.
- Use port 18770 for parallel candidate verification.

## 0.1.0 — 2026-12-05

Based on Tela H3 Studio 0.3.3 by Shawll (panxxpan). See LICENSE.

- studio/app.py: SkyHowl identity/version; external engine path; isolated model environment/cache and preferred port; swap MP4 encoder preflight and actual duration metadata.
- studio/static/index.html: SkyHowl workspace layout, docked task log, visible primary action, source preview and trial range.
- Added separate SkyHowl launcher, application guide and release packager. Original launcher retained as upstream reference.
