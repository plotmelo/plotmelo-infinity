# Setup and runtime notes

Target: Linux x86-64, CPython 3.12. The recovered environment used the versions listed
in requirements.txt. Exact package availability on a clean host is not yet verified.
Rhubarb requires its bundled resource directory beside the binary.
Use FFMPEG, RHUBARB, PM_MODEL_DIR, PM_ESPEAK_DIR, and PM_AUDIO_DIR environment variables
to override paths; PM_ESPEAK_DIR must contain libespeak-ng.so and espeak-ng-data.
No tool/model is automatically downloaded by this launcher.

The model files used during the recovered test had SHA-256:
- fr_FR-upmc-medium.onnx: 5fb1f33170653efe62f5d209d7c89743c5402e24e6010cb0b66cd39ec836e315
- fr_FR-upmc-medium.onnx.json: ee6df9a4ee72b042c0f8dc666bf3045c8a0c126c71b7bc5e45d2c61bcbdf8954

Upstream revisions can change. If the hash differs, do not assume compatibility;
review model provenance, JSON speaker IDs and license, then run diagnostics.
The release candidate does not include speech weights or voice samples.

The legacy Pocket adapter sources are included for reference, but their old portable
installer and runtimes are not distributed. The public launcher rejects non-UPMC
voice profiles explicitly. The separately preserved private distribution remains
unchanged and is not required for the UPMC workflow.

Generated intermediate files include JPEG frames, WAV tracks, plan JSON and quality
reports; do not commit them. The software is designed for local, trusted inputs, not
an unauthenticated public rendering service.
