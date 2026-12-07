# SkyHowl Tela Studio v0.1.7

从 v0.1.6 起，可在「设置 → 检查更新 → 立即更新」完成后续升级。程序自动下载、校验、备份、重启并刷新页面；运行任务期间不能更新。v0.1.5 及更早版本需先用下述脚本升级一次。

[English](./README.en.md)

SkyHowl Tela Studio 基于 Shawll（panxxpan）的 Tela Studio 0.3.3，融合原版 0.3.7 的生成预览和素材引用，使用 Tela 引擎在本机运行 MiniMax H3，提供视频换人、视频生成和超清生图。

发布包包含应用代码。Tela 引擎、CUDA 运行库和模型权重需另行准备。

## 界面预览

![SkyHowl Tela Studio 的视频生成专业模式](./docs/screenshots/skyhowl-studio-pro.png)

## 需要准备什么

- Windows 10 或 11，NVIDIA 显卡，显存 6GB 起步。tela 的预编译包面向 sm_86、sm_89、sm_120 三种架构（RTX 30、40、50 系），能否运行以 [tela 的说明](https://github.com/sfumato-ai/tela) 为准。
- 显卡驱动需支持 CUDA 12.8 或更高版本（Windows 推荐 572+ 驱动）。
- 硬盘留出 50GB 以上放模型。电脑里已有 ComfyUI 模型的，可在「模型管家」中零空间安全复用（仅硬链接 MiniMax-H3 文件，不污染其他模型）。
- 物理内存不超过 32GB 的电脑，建议把 Windows 虚拟内存设为 45GB–65GB（放在固态硬盘上），界面会自动读取本机真实可用提交内存给出防爆提醒。
- Python 3.9 以上。没装也没关系，首次启动会自动下载免安装版 Python 3.12。
- 到 [tela Releases](https://github.com/sfumato-ai/tela/releases) 下载 Windows 压缩包 `tela-windows-x86_64.zip` 并解压。本项目面向 **tela v0.4.7+** 开发。

## 安装与更新

1. 下载并解压 GitHub Releases 的完整 ZIP。
2. 下载官方 Tela Windows 引擎包，按下方目录树解压。准备含 `libx264` 的 FFmpeg。
3. 双击 **启动 SkyHowl Tela.cmd**，使用期间保持后台窗口开启。
4. 打开「模型管家」，关联已有 ComfyUI 模型目录或按需下载 H3 模型。
5. 已有用户请等待任务结束并关闭 Studio，在另一个目录解压新版 ZIP，运行其中的 **Update SkyHowl.cmd**，输入原安装目录。详见 [升级和回退说明](./SKYHOWL.md#就地更新)。

### 目录结构

把 SkyHowl 完整包和 Tela 官方引擎解压到同一个父目录下。下面以 Windows 的 `D:\SkyHowl-Tela-Studio\` 为例：

```text
D:\SkyHowl-Tela-Studio\          自建的父目录
├── SkyHowl-Tela-Studio-0.1.7\           SkyHowl 发布 ZIP 解压后
│   ├── studio\                        应用代码和界面资源
│   ├── 启动 SkyHowl Tela.cmd            双击启动
│   ├── Update SkyHowl.cmd              已安装用户的更新入口
│   ├── studio_config.json              使用后生成的配置
│   └── outputs\                       运行时生成，用来存放作品
└── Tela-v0.4.27\                       Tela 官方 Windows 引擎包解压后
    └── bin\
        └── tela.exe
```

启动脚本在该布局下优先从相邻目录查找引擎。也可以把官方引擎解压到应用目录，使 `bin\tela.exe` 与 `studio\` 同级，或用 `SKYHOWL_TELA_EXE` 指向其他位置。FFmpeg 和 H3 模型单独准备，已有 ComfyUI 模型可直接在模型管家关联。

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
