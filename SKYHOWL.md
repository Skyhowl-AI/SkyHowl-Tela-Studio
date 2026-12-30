# SkyHowl Tela Studio 0.2.11

当前安装与引擎版本参见 README.md。以下为历史版本的开发记录。

## SkyHowl Tela Studio 0.1.7

基于 Shawll（panxxpan）的 Tela H3 Studio 0.3.3，本版融合了 0.3.7 的生成预览、素材引用、专业工作区与模型管理。保留上游 LICENSE，SkyHowl 的界面、版本更新与启动器改动见 CHANGELOG。默认只监听本地回环地址，端口从 18774 起。

双击 `启动 SkyHowl Tela.cmd`。可以将官方引擎解压到与应用相邻的 `Tela-v0.4.27` 目录，或设置 `SKYHOWL_TELA_EXE` 指向已安装的 `tela.exe`。也可将官方引擎准备到应用目录的 `bin`。模型目录可在模型管家中选择，或通过 `TELA_MODELS` 指定。FFmpeg 需包含 `libx264`。

## 上游能力索引

| 功能 | 主要入口 |
| --- | --- |
| 新手与专业界面同步 | static/index.html 的 setMode、syncSwapField、syncVidField、syncImgField |
| 视频换人 | /api/generate/swap，试片或全片、双 AI 识别、多角色参照、原片裁剪、固定区域模糊、并排及卷帘 |
| 视频生成 | /api/generate/video，文生、单图、多参、首尾帧、音轨、滑窗与采样 |
| 超清生图 | /api/generate/image，H3-Image 或视频底座单帧回退、成图送入其他任务 |
| 模型管家 | model_registry.py，模型扫描、ComfyUI 关联、权重下载、INT4/NVFP4 量化、显存预算 |
| 配方与提示词 | /api/recipes、parse-comfy、analyze-media、ai-write-prompt、polish-prompt |
| 运行与素材 | /api/upload、task、logs、gallery，进度、日志、停止、作品与参数复用 |

上游人头模糊为固定位置裁区，人物移动时需要另行验收。AI 辅助需要单独配置兼容服务。其余能力由上游继承，逐项 GPU 生产验证需按素材与模型运行。

## 发行方式

发布包仅包含应用源代码。引擎、运行库和模型需另行准备。分支版本由 app.py 的 STUDIO_VERSION 管理，变更写入 CHANGELOG。对外分发前核对 LICENSE 第 2–4 条的适用条件，保留原版权、许可证和修改说明。引擎、FFmpeg、CUDA 和模型另行核对许可。


## 就地更新

应用目录保留原名即可。新版 ZIP 中只提供 SkyHowl 启动入口；升级不会删除原目录中已有的旧版启动文件。

在安装目录的 `release_repo.txt` 写入公开仓库的 `OWNER/REPO`，或通过 `SKYHOWL_RELEASE_REPO` 设置。进入设置点击「检查 Studio 更新」，然后从 GitHub 正式发布页下载完整 ZIP。解压到临时目录，关闭 Studio，再运行新版包的 `Update SkyHowl.cmd`，输入旧安装目录。脚本备份旧应用文件，并保留模型、引擎、配置和作品。

更新后从原快捷方式启动。若新版启动异常，关闭 Studio，从脚本输出的 `skyhowl-backup-*` 目录将旧应用文件复制回原安装目录，保留现有目录中的用户数据。
