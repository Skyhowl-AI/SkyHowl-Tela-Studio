# SkyHowl Tela Studio v0.1.8

[中文](./README.md)

SkyHowl Tela Studio is a Windows workspace for running MiniMax H3 locally. Generate videos with sound from text, images, multiple references, or first and last frames. Replace characters in footage, generate high-resolution stills, and reuse settings from the gallery.

SkyHowl provides the interface for configuring inputs, managing models, and monitoring jobs. It calls the [Tela engine](https://github.com/sfumato-ai/tela) to run inference on your NVIDIA GPU. The GitHub ZIP contains Studio. Set up the Tela engine, CUDA runtime, FFmpeg, and model weights separately.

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
5. From v0.1.6 onward, use Settings → Check Update → Update Now. Studio downloads, verifies, backs up, restarts and reloads automatically. Finish active tasks first. v0.1.5 and older require one manual upgrade using the script below. See [update and recovery instructions](./SKYHOWL.md#就地更新).

### Directory layout

Use the folder containing **启动 SkyHowl Tela.cmd** as the installation root. For a fresh GitHub installation, extract the Studio ZIP, then merge the contents of the official Tela Windows archive into that folder, keeping its runtime files in their original relative locations.

```text
SkyHowl-Tela-Studio\
├── 启动 SkyHowl Tela.cmd
├── Update SkyHowl.cmd
├── studio\
├── bin\
│   ├── tela.exe
│   ├── ffmpeg.exe
│   └── ffprobe.exe
├── assets\
├── presets\
├── python_embeded\
├── model\
├── studio_config.json
└── outputs\
```

Place FFmpeg and FFprobe in `bin\` or make them available on `PATH`. `python_embeded\` can be prepared on first launch. Studio creates `studio_config.json` when settings are saved and stores generated media in `outputs\`. The local `model\` folder is optional when you link an external model directory. Engine updates installed from Settings go into `engines\<version>\`, and `tela_engine.txt` identifies the active engine.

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
