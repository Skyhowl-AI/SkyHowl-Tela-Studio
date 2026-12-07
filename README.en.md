# SkyHowl Tela Studio v0.1.7

From v0.1.6 onward, use Settings → Check Update → Update Now. Studio downloads, verifies, backs up, restarts and reloads automatically. Finish active tasks first. v0.1.5 and older require one manual upgrade using the script below.

[中文](./README.md)

SkyHowl Tela Studio builds on Tela Studio 0.3.3 by Shawll (panxxpan). It integrates the preview and media-reference features from upstream 0.3.7 and uses the Tela engine to run MiniMax H3 locally for character replacement, video generation, and high-resolution images.

The release contains the application code. The Tela engine, CUDA runtime, and model weights are distributed separately.

## Interface preview

![SkyHowl Tela Studio video generation in Pro Mode](./docs/screenshots/skyhowl-studio-pro.png)

## Requirements

- Windows 10 or 11 with an NVIDIA GPU (6 GB VRAM minimum). Prebuilt tela binaries target `sm_86`, `sm_89`, and `sm_120` (RTX 30, 40, and 50 series).
- NVIDIA driver supporting CUDA 12.8+ (572+ recommended on Windows).
- At least 50 GB of free disk space for models (existing ComfyUI models can be safely reused via zero-space H3-only hardlinks).
- For machines with 32 GB RAM or less, configure a 45–65 GB Windows page file on SSD. Tela Studio reads your real available commit memory and VRAM to provide live OOM guidance.
- Python 3.9+ (automatically downloads portable Python 3.12 on first launch if missing).
- Extract `tela-windows-x86_64.zip` from [tela Releases](https://github.com/sfumato-ai/tela/releases). Built for **tela v0.4.7+**.

## Install and update

1. Download and extract the full ZIP from GitHub Releases.
2. Extract the official Tela Windows archive using the layout below. Use an FFmpeg build with `libx264`.
3. Launch **启动 SkyHowl Tela.cmd**. Keep the background console open while using the app.
4. Open **Model Manager** to select existing ComfyUI models or download the required H3 weights.
5. To update, let your tasks finish and close Studio. Extract the new ZIP to a separate folder, run **Update SkyHowl.cmd**, and enter the current installation path. See [update and recovery instructions](./SKYHOWL.md#就地更新).

### Directory layout

Extract the SkyHowl release archive and the official Tela Windows archive into a common parent folder:

```text
D:\SkyHowl-Tela-Studio\          Parent folder you create
├── SkyHowl-Tela-Studio-0.1.7\           Extracted SkyHowl release ZIP
│   ├── studio\                        Application and UI files
│   ├── 启动 SkyHowl Tela.cmd            Start the app
│   ├── Update SkyHowl.cmd              Update an existing installation
│   ├── studio_config.json              Created when settings are saved
│   └── outputs\                       Created at runtime for generated media
└── Tela-v0.4.27\                       Extracted official Tela Windows archive
    └── bin\
        └── tela.exe
```

The launcher checks the sibling engine folder first. You can also extract the official engine into the app folder with `bin\tela.exe` alongside `studio\`, or point `SKYHOWL_TELA_EXE` to an existing executable. Set up FFmpeg and the H3 models separately. Model Manager can reuse an existing ComfyUI models directory.

## Key Features

- **Dual Workspaces & Pipeline Guard**: Seamless sync between **Beginner Mode** and **Pro Mode** (`01 Pipeline/Model -> 02 Inputs/Prompt -> 03 Canvas/Windowing -> 04 Sampling & Anti-Conflict`), uniform 6-card quick pipeline switcher (LightX2V 8-step, Pika 6-step, CZX 15-step, Native 25-step + TeaCache, pi-H3 4-step DWD, Auto Reset), live L0–L6 conflict foolproofing, and a mandatory Pre-Flight Parameter Check before every launch.
- **Single-Pass Default & Adaptive 6GB–32GB+ Block Streaming**: Video generation renders in ONE continuous pass by default (never silently splitting into windows unless explicit `||` beats are present, preventing story repetition). Adaptive `--vram-budget` 50-block streaming covers 6G / 8G / 10G / 12G / 16G / 24G / 32G+ GPUs (with `--preload-codecs off` on ≤12GB), plus user-selectable **Low / Recommended / High / Custom GB** VRAM safety lines in Settings.
- **Character Swap**: Frame-locked side-by-side & draggable curtain comparison, aspect-preserving center crop, 5-second preview or unlimited full-length swap, anti-bleed controls.
- **Video Generation**: Standard T2V/I2V, Multi-Ref (`≤9 images + 1 video + 1 audio`), and First/Last Frame (FL2VA). Official `0.4 / 0.5 / 0.7 / 0.98 / 1.5 / 2.0 MP` resolution ladder, decimal durations (e.g. `2.5s`) auto-snapping to the nearest `17k+5` frame grid, prompt-driven `||` Context Window beat sizing, and `v0.4.7` `--crf` / `--pix-fmt` / `--cuda-graph` / `vae-video-enc` controls in Pro Mode.
- **Sampling Recipes, ComfyUI Importer & Official H3 AI Prompting**: Interactive SVG `--knots` Sigmas editor, ComfyUI JSON extractor (ignoring bypassed strength=0 LoRAs), and duration-aware AI prompt writer following official MiniMax-H3 formatting (`[Shot 1]`, verbatim `<d>` dialogue, `N/A` default music).
- **16MP Still Image**: Defaults to native **H3-Image** (6-step PDD with `--audio none` and Ostris 2D Image VAE), automatically falling back to a video checkpoint single-frame only if H3-Image is not installed; includes corrected aspect grids (`4MP / 8MP / 16MP`) and one-click handoff to Swap or Video.

## License

[Source-Available Community License v1.0](./LICENSE). Free for personal, non-commercial use. Organizations at or above USD 1 million in annual revenue or cumulative funding need a commercial license. Redistribution must keep the license and mark any changes.

[Upstream attribution and changes](./UPSTREAM-NOTICE.md)
