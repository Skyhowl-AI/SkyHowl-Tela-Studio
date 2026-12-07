# Changelog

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
