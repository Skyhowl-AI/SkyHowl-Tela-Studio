# SkyHowl Tela Studio v0.2.11

[中文](./README.md)

SkyHowl Tela Studio is a Windows workspace for running MiniMax H3 locally. Generate videos with sound from text, images, multiple references, or first and last frames. Replace characters in footage, generate high-resolution stills, and reuse settings from the gallery.

SkyHowl provides the interface for configuring inputs, managing models, and monitoring jobs. It calls the [Tela engine](https://github.com/sfumato-ai/tela) to run inference on your NVIDIA GPU. The GitHub ZIP contains Studio. Set up the Tela engine, CUDA runtime, FFmpeg, and model weights separately.

## What's new in v0.2.11

- Studio and official Tela ZIP downloads resume after interruptions. Temporary failures get up to four retries, normally after 1, 2, 4 and 8 seconds. Click Update again after connectivity returns to resume matching partial files.
- If the server ignores Range, downloading restarts from zero. SHA-256 validation precedes installation. A failed check discards the corrupted partial. If only Tela failed, click Update again.
- Partial files live in sts-update-cache and engines/update-cache. This applies once this updater is running, not to the initial download by an older version or to model downloads.

## What's new in v0.2.10

Recommended engine [Tela v0.5.26](https://github.com/sfumato-ai/tela/releases/tag/v0.5.26).

- Per-image render remains the default. Open the engine panel on the image tab, apply Smart or Always, then preload. Preloading does not generate an image. Settings last for the server session.
- Use standard H3 Image text-to-image with CFG 1 and Euler. The next preload or generation reloads changed checkpoints, LoRAs or weights. References, inpainting, video and unsupported settings use render. Check engine_route in image metadata.
- Smart mode releases the engine after 15 idle minutes by default (1–120). The panel samples whole-device VRAM every 1.5 seconds. Release manually on shared machines. Closing the browser leaves the server running.
- Expand image, video or swap prompts to edit next to reference assets. Click an asset or type @ to insert a reference. Apply with Ctrl/Cmd + Enter or restore a cancelled draft in the same tab with unchanged inputs.
- Stop the server after jobs finish and back up your installation. For v0.2.5 and earlier use Update SkyHowl.cmd from the new archive to include H3 prompt files. Do not install over v0.3.x.

## Features carried over

- The desktop workspace puts the media library on the left, the viewer in the center and Beginner or Pro controls on the right. Import media, then click it to use it in the current task. Imports stay listed for this page session. Open Manage results for favorites, logs, output folder and settings reuse.
- Video and upscaled video previews support timeline seeking, stepping and frame capture to local uploads. Browser-decodable clips up to 90 seconds and 24 MiB can show audio waveforms. Change languages in Settings.
- Open Infinite Canvas (beta), write a prompt and run the image node. Once the image appears, describe the motion and run the video node. Drag headers to move nodes and scroll to zoom. Browser autosave and JSON exports reference local media. Back up the files separately.
- Pro adds Spectral, LiteCa and first/last anchors for multiple references. Mark swap references BG for environment guidance. TaoMate needs separate upsampler and adapter weights.
- Choose NVENC or let the engine manage VRAM. Long Windows prompts can switch to sidecar metadata. Collapse previews, search LoRAs and inspect favorites.
- Optional STS canvas patches use the official release asset sts-canvas-v1.js with GitHub SHA-256 verification, backup and rollback. The bundled workspace runs without patches.
- Linux beta requires Python 3.11+, venv, FFmpeg and Linux Tela. From the app directory run `TELA_EXE=/path/to/tela python3 update_studio.py --linux` and open http://127.0.0.1:18774. First launch installs dependencies and creates start-sts.sh. Update Linux engines manually.

## Interface preview

![SkyHowl Tela Studio video workspace in English](./docs/screenshots/skyhowl-studio-en.png)

## Requirements

- Windows 10 or 11 with an NVIDIA GPU (6 GB VRAM minimum). Prebuilt tela binaries target `sm_86`, `sm_89`, and `sm_120` (RTX 30, 40, and 50 series).
- NVIDIA driver supporting CUDA 12.8+ (572+ recommended on Windows).
- At least 50 GB of free disk space for models (existing MiniMax-H3 models can be found in ComfyUI subfolders with a read-only scan).
- For machines with 32 GB RAM or less, configure a 45–65 GB Windows page file on SSD. Tela Studio reads your real available commit memory and VRAM to provide live OOM guidance.
- Python 3.9+ (automatically downloads portable Python 3.12 on first launch if missing).
- Extract `tela-windows-x86_64.zip` from [tela Releases](https://github.com/sfumato-ai/tela/releases). Built for **tela v0.4.7+**.

## Install and update

1. Download and extract the full ZIP from GitHub Releases.
2. Extract the official Tela Windows archive using the fresh-install instructions below. Use an FFmpeg build with `libx264`.
3. Launch **启动 SkyHowl Tela.cmd**. Keep the background console open while using the app.
4. Open **Model Manager** to select existing ComfyUI models or download the required H3 weights.
5. **Upgrading from v0.2.5 or earlier to v0.2.11**. Close STS, extract the new release ZIP, and run its `Update SkyHowl.cmd`. Select the existing installation directory or its `app` subfolder for an organized installation. Install the appropriate weights to use SelfLift and RelayVSR 4×. Keep using Tela v0.5.26 if it is already installed.

### Directory layout

**Fresh install from GitHub ZIP.** The extracted ZIP uses a flat layout. The launcher sits alongside `studio`. Merge the official Tela Windows archive at that level and keep `bin`, `assets`, and `presets` in their original relative locations.

**Organized Windows install.** If the outer folder contains both `app` and `outputs`, use this layout.

```text
SkyHowl-Tela-Studio\
├── 启动 SkyHowl Tela.cmd
├── README.md
├── outputs\
└── app\
    ├── 启动 SkyHowl Tela.cmd
    ├── Update SkyHowl.cmd
    ├── studio\
    ├── bin\                 tela.exe, ffmpeg.exe, ffprobe.exe
    ├── engines\             Installed Tela engine versions
    ├── assets\
    ├── presets\
    ├── python_embeded\
    ├── model\               Optional local model directory
    ├── outputs\             Junction to the outer outputs folder
    ├── support\             Documentation, licenses, and maintenance files
    ├── studio_config.json
    └── tela_engine.txt       Selected Tela engine version
```

Launch Studio using the outer launcher script. Select `app` as the target for manual updates. When installing the bundled Tela engine manually, merge the official archive into `app`. The outer `outputs` folder contains the generated files, and `app\outputs` points to the same location. You can link an external model directory in Model Manager.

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

