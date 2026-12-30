# SkyHowl Tela Studio v0.2.11

[English](./README.en.md)

SkyHowl Tela Studio 是 Windows 上的 MiniMax H3 本地创作台。支持文字、单图、多参考素材和首尾帧生成有声视频，也可以替换原视频中的人物、生成超清图片，并在作品画廊回看成片和复用参数。

SkyHowl 提供参数设置、模型管理和任务监控界面，调用 [Tela 引擎](https://github.com/sfumato-ai/tela) 在 NVIDIA 显卡上运行推理。GitHub 的 ZIP 包含 Studio 应用，Tela 引擎、CUDA 运行库、FFmpeg 和模型权重需另行准备。

## v0.2.11 更新

- STS 安装包和 Tela 官方引擎 ZIP 支持断点续传。网络读取中断或服务器暂时不可用时，最多自动重试 4 次，通常间隔 1、2、4、8 秒。超过重试次数后，网络恢复时重新点击「更新」，相同校验值的未完成文件可继续下载。
- 服务器未接受 Range 请求时从头下载。下载完成后必须通过 SHA-256 校验，校验失败会清除损坏的分片，保留原安装。STS 与引擎分阶段更新，若只有引擎失败，可再次点「更新」。
- 未完成的 ZIP 分别保存在安装目录的 sts-update-cache 与 engines/update-cache。成功后自动移走分片。更换版本不复用不同内容的分片。功能从运行新版更新器时生效，不改变旧版首次下载行为，也不接管模型下载。

## v0.2.10 更新

推荐 [Tela v0.5.26](https://github.com/sfumato-ai/tela/releases/tag/v0.5.26)。

- 默认按次加载（render）。在生图页点顶栏「按次加载」，选择智能常驻或始终常驻，点「应用模式」，再点「预加载」。预加载不出图。模式只对当前后台会话生效。
- 推荐普通 H3 Image 文生图，CFG 1，Euler，8 步。切换主模型、LoRA 组合或权重后，下次预加载或生成时重载。参考图、重绘、视频及不兼容配置继续按次加载。图片旁的 .meta.json 中可核对 engine_route。
- 智能模式默认空闲 15 分钟后释放，可设 1–120 分钟。面板约每 1.5 秒刷新全卡显存，包含其他程序占用。共享工作站用完请点「立即释放」。关闭网页仍会保留后台。
- 生图、视频、换人页点「展开编辑」，左侧选参考资产，右侧编辑提示词。可拖动分隔线，点资产或输入 @ 插入引用。Ctrl / Cmd + Enter 应用，取消或 Esc 后可在同一标签页、相同来源与资产下恢复草稿。
- 旧版升级请等队列结束并退出后台，先备份安装目录。v0.2.5 及更早版本请务必使用新包中的 Update SkyHowl.cmd，旧更新器会漏装 H3 提示词文件。v0.3.x 不适用。

## 此前版本功能

- 桌面工作台左侧为素材库，中间监看成片，右侧保留新手和专业参数。点击「导入」后再点素材可送入当前模式，导入列表随本页会话保留。点击作品可切回对应任务。收藏、日志、输出目录和参数在「作品管理」内。
- 视频和视频超分结果支持时间线定位、播放、步进和取帧。短片可显示音频波形（90 秒内、24 MiB 以内，需浏览器支持解码）。取帧会上传 PNG 至本机素材库。语言切换位于全局设置。
- 点顶栏「无限画布」进入实验工作区。先填提示词，在生图节点点生成，图片回填后再填视频提示词并生成。拖动标题移动节点，滚轮缩放。工程自动保存在本浏览器，导出 JSON 只含引用，迁移前请另存素材。
- 专业模式加入 Spectral、LiteCa 和多参首尾帧。换人附图可勾选 BG，看片与润色将其用于环境。TaoMate 超分需要额外的 upsampler 和 adapter 权重。
- 设置支持 NVENC 编码及不限制显存预算。Windows 长提示词自动切换旁路元数据。支持折叠预览与最近作品、搜索 LoRA、查看收藏数量。
- 画布补丁只从 STS 官方正式发布读取 sts-canvas-v1.js，验证 GitHub SHA-256 后备份并安装，可回滚。未提供补丁时使用内置版。
- Linux 实验启动需 Python 3.11+、venv、FFmpeg 和 Linux 引擎。在应用目录执行 `TELA_EXE=/path/to/tela python3 update_studio.py --linux`，然后访问 http://127.0.0.1:18774 。首次启动会安装依赖并生成 start-sts.sh。Linux 请手动更新引擎。

## 界面预览

![SkyHowl Tela Studio 中文视频生成界面](./docs/screenshots/skyhowl-studio-zh.png)

## 需要准备什么

- Windows 10 或 11，NVIDIA 显卡，显存 6GB 起步。tela 的预编译包面向 sm_86、sm_89、sm_120 三种架构（RTX 30、40、50 系），能否运行以 [tela 的说明](https://github.com/sfumato-ai/tela) 为准。
- 显卡驱动需支持 CUDA 12.8 或更高版本（Windows 推荐 572+ 驱动）。
- 硬盘留出 50GB 以上放模型。电脑里已有 ComfyUI 模型的，可在「模型管家」中关联并只读扫描 MiniMax-H3 模型子目录。
- 物理内存不超过 32GB 的电脑，建议把 Windows 虚拟内存设为 45GB–65GB（放在固态硬盘上），界面会自动读取本机真实可用提交内存给出防爆提醒。
- Python 3.9 以上。没装也没关系，首次启动会自动下载免安装版 Python 3.12。
- 到 [tela Releases](https://github.com/sfumato-ai/tela/releases) 下载 Windows 压缩包 `tela-windows-x86_64.zip` 并解压。本项目面向 **tela v0.4.7+** 开发。

## 安装与更新

1. 下载并解压 GitHub Releases 的完整 ZIP。
2. 下载官方 Tela Windows 引擎包，按下方「GitHub ZIP 全新安装」的说明解压。准备含 `libx264` 的 FFmpeg。
3. 双击 **启动 SkyHowl Tela.cmd**，使用期间保持后台窗口开启。
4. 打开「模型管家」，关联已有 ComfyUI 模型目录或按需下载 H3 模型。
5. **从 v0.2.5 或更早版本升级到 v0.2.11**：关闭 STS，解压新版正式 ZIP，运行新版包内的 `Update SkyHowl.cmd`，输入现有安装目录。分层安装请选择 `app`。如需使用 SelfLift 与 RelayVSR 4×，请安装对应权重。已有 Tela v0.5.26 可继续使用。

### 目录结构

**GitHub ZIP 全新安装。** ZIP 解压后是平铺结构，启动脚本与 `studio` 同级。将官方 Tela Windows 包的内容合并到这一层，保持 `bin`、`assets` 和 `presets` 的相对位置。

**已整理的 Windows 安装。** 如果外层同时有 `app` 和 `outputs`，目录如下。

```text
SkyHowl-Tela-Studio\
├── 启动 SkyHowl Tela.cmd
├── README.md
├── outputs\
└── app\
    ├── 启动 SkyHowl Tela.cmd
    ├── Update SkyHowl.cmd
    ├── studio\
    ├── bin\                 tela.exe、ffmpeg.exe、ffprobe.exe
    ├── engines\             已安装的 Tela 更新版本
    ├── assets\
    ├── presets\
    ├── python_embeded\
    ├── model\               可选的本地模型目录
    ├── outputs\             指向外层 outputs 的目录联接
    ├── support\             文档、许可和维护资料
    ├── studio_config.json
    └── tela_engine.txt       当前选中的 Tela 更新版本
```

双击外层启动脚本即可。手动更新时，将 `app` 作为目标目录。若手动安装 Tela 基础引擎，将官方包合并到 `app`。外层 `outputs` 是实际作品目录，`app\outputs` 指向同一位置。可在模型管家关联外部模型目录。


## 主要功能

- **双工作区互通与一键推理流派**：右上角一键切换**新手模式**（三步直出，与专业模式流派实时同步）与**专业模式**（按 01 流派与底座 → 02 素材剧本 → 03 画布与滑窗 → 04 采样防冲突组织），内置等宽 6 格推理流派快捷切换（LightX2V 8步 / Pika 6步 / CZX 15步 / 原生 25步 TeaCache / pi-H3 4步 DWD / 自动重置），含 L0–L6 实时防呆拦截与运行前最终参数体检弹窗。
- **单次整段直出 + 全系显卡按块流式安全线**：视频生成默认**整段一次直出不主动切窗**（避免无 `||` 时剧情重复），显存吃紧时自动按 6G / 8G / 10G / 12G / 16G / 24G / 32G+ 档位注入 `--vram-budget` 50 层按块流式护航（6G–12G 自动配套 `--preload-codecs off`）；右上角「设置」支持手动切换**最低保守 / 推荐安全 / 最高激进 / 自定义 GB** 显存安全线；仅当提示词明确写出 `||` 分段时才按段数精准匹配完整单窗。
- **视频换人**：上传角色图与原动作视频，支持 AI 识别目标与新角色、5 秒试片或完整原片输出、等比居中裁剪不拉伸、并排锁帧与拖拽卷帘实时对比。
- **视频生成**：支持文生/单图、多参（最多 9 图 + 1 视频 + 1 音频）、首尾帧（FL2VA）；提供官方标准比例 × `0.4 / 0.5 / 0.7 / 0.98 / 1.5 / 2.0 MP` 像素档位；支持 `2.5s` 等小数秒自动贴合最近 `17k+5` 帧网格及不限 60 秒的长视频 Context Window 分窗生成；专业模式支持 `v0.4.7` 的 `--crf`、`--pix-fmt`、`--cuda-graph`、`vae-video-enc/dec` 细粒度控制。
- **采样配方与 ComfyUI 导入**：支持手动 `--knots` Sigma 曲线编辑与可视化，并可从 ComfyUI API / 工作流 JSON 中提取高价值画质参数（自动忽略 strength=0 绕过节点）并永久保存。
- **超清生图**：默认优先使用原生 **H3-Image**（6 步 PDD 直出 `4MP / 8MP / 16MP`，自动补齐 `--audio none` 与 Ostris 2D 去网格 VAE），仅本机未安装 H3-Image 时才自动向下兼容降级为视频底座出单帧；成图可一键「→ 送去换人」或「→ 送去生视频」。
- **AI 视觉写词辅助（可选）**：点右上角「设置」填写 OpenAI 兼容接口（智谱、DeepSeek、通义、OpenAI、Ollama 等）后，按官方 MiniMax-H3 规范结合目标时长与段数生成提示词（保留原语言台词不附英文重复翻译、默认 `non_diegetic_music: N/A`）；不配置也可离线使用全部渲染功能。

生成的结果保存在 `outputs\` 目录，并附带 `.meta.json` 参数元数据，支持画廊一键回看与复用参数。

## 许可

[Source-Available Community License v1.0](./LICENSE)。个人非商业使用免费；年营收或累计融资达到 100 万美元的组织需要商业授权；再分发要保留协议并注明改动。

[上游署名与修改说明](./UPSTREAM-NOTICE.md)
