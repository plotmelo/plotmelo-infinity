# Third-party audit and attribution

This source-only candidate deliberately separates code from third-party binaries,
weights, recorded sound and prior rendered films. It is not a legal certification.

| Component | License / provenance | Distribution decision |
|---|---|---|
| Plotmelo project-owned code | Proposed GPL-3.0-or-later; author approval pending | Source, editable |
| UPMC Pierre/Jessica | [Piper distribution](https://huggingface.co/rhasspy/piper-voices/tree/main/fr/fr_FR/upmc/medium) has MIT repository metadata; [model card](https://huggingface.co/rhasspy/piper-voices/blob/main/fr/fr_FR/upmc/medium/MODEL_CARD) identifies CC BY-SA 4.0 datasets and a pretrained Hi-Fi TTS base. See [Pierre](https://github.com/marytts/upmc-pierre-data), [Jessica](https://github.com/marytts/upmc-jessica-data). | Model and rendered audio excluded pending rights review; user acquires separately |
| eSpeak NG | [GPL-3.0 and other notices](https://github.com/espeak-ng/espeak-ng); [loader](https://github.com/thewh1teagle/espeakng-loader) MIT | External dependency; GPL-compatible source proposal for direct ctypes binding |
| ONNX Runtime | [MIT and third-party notices](https://github.com/microsoft/onnxruntime) | External dependency |
| NumPy, Pillow, Python | BSD, HPND and PSF licenses respectively; upstream notices govern | External dependencies |
| FFmpeg/libx264 | [Build-dependent LGPL/GPL terms](https://ffmpeg.org/legal.html); x264 GPL/commercial | External executable, not redistributed |
| Rhubarb Lip Sync | [MIT and bundled notices](https://github.com/DanielSWolf/rhubarb-lip-sync) | External executable; original license notice retained |
| DM Sans | [SIL OFL 1.1](https://github.com/googlefonts/dm-fonts) | Original font and its OFL included unchanged |
| Pocket TTS | [MIT source](https://github.com/kyutai-labs/pocket-tts), model/profile licenses vary | Optional historical adapter source only, no weights |
| Commercial music used privately | No verified redistribution rights | Never included; procedural score is default |
| Existing motion/rigging research | Prior project supplied MIT/Apache notices in licenses/ | Notices preserved; provenance of any adapted source requires maintainer confirmation |

Optional recorded laughs: earlier project documentation lists these Freesound files as
CC0. They are **not included**; recheck current pages and download original files under
their own terms, then encode to MP3 into PM_AUDIO_DIR if desired: bref (jodybruchon 459455),
fort (JotrainG 720133), enfant (FunWithSound 367493), groupe (kikorurelas 767470),
salle (MDRivet 269461). https://freesound.org/

The earlier large archive includes standalone runtimes, binaries, sample audio and
other content. Its redistribution is not approved by this audit. Preserve all
upstream notices on future additions and do not assume a repository-level license
covers every asset or model.
