# Upstream attribution and changes

SkyHowl Tela Studio is an independent derivative of [Tela H3 Studio](https://github.com/panxxpan/Tela-H3-Studio) by Shawll (panxxpan). This version incorporates changes from the upstream [v0.4.11 release](https://github.com/panxxpan/Tela-H3-Studio/releases/tag/v0.4.11). The upstream copyright and Source-Available Community License v1.0 are preserved in [LICENSE](LICENSE).

| Files | SkyHowl changes |
| --- | --- |
| `studio/app.py` | SkyHowl identity and local paths, engine override, extra aspect ratios, task timing, and a dedicated GitHub release check. |
| `studio/static/index.html`, `studio/static/locales/en.json` | SkyHowl layout and navigation, swap-mode labels, thumbnails, extra aspect ratios, and update controls. |
| `studio/bootstrap.ps1` | SkyHowl console branding. |
| `studio/static/skyhowl.css`, `studio/static/skyhowl-mark.svg` | SkyHowl theme and STS mark. |
| Launch, update, and packaging scripts | SkyHowl launch entry, in-place update with backup, and allowlisted distribution archive. |
| README and release documentation | SkyHowl installation, version history, and release instructions. |

The [Tela engine](https://github.com/sfumato-ai/tela), CUDA libraries, FFmpeg and model weights are separate dependencies. This distribution does not include them or grant rights to them.
