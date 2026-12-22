# Gotchas: problems already solved

Check this list before debugging anything. Each entry gives the symptom, the cause and the fix that worked.

## Footage and colour
- **iPhone clips look grey and washed out.** They are HLG HDR (BT.2020, arib-std-b67), so a plain conversion looks flat. Use tone-map setting C (`reel.media.TONEMAP_C`) and tag the final file BT.709, or Instagram shows it washed out.
- **The video appears sideways.** The camera stores it at 1920×1080 with rotation −90. ffmpeg auto-rotates, so the result is native 1080×1920 portrait. Don't add a transpose.
- **ffmpeg says "No such filter: zscale" (or `subtitles` / `drawtext` is missing).** That ffmpeg build lacks zimg (or libass / freetype). Homebrew's plain `ffmpeg` formula has none of them. On a Mac, `setup/setup-mac.sh` checks the filters and, if any is missing, installs Homebrew's `ffmpeg-full` and links it as `ffmpeg` (Apple Silicon), or builds the `homebrew-ffmpeg/ffmpeg` tap formula with `--with-zimg --with-libsoxr` (Intel). Check with `ffmpeg -hide_banner -filters | grep zscale` and `python -m reel doctor`. If `brew upgrade` later re-links the plain `ffmpeg`, run `brew unlink ffmpeg && brew link --force --overwrite ffmpeg-full`.
- **Face detection for crops.** OpenCV 5 dropped the Haar cascades. Crops were set by hand on a gridded frame (`crops.A` / `crops.B` in `reel.yaml`). Do the same for a new setup: export one frame with a 100 px grid and pick the boxes.

## Transcription
- **faster-whisper crashes on a `metadata_errors` argument.** PyAV's API changed. Decode the audio through ffmpeg to f32le mono 16 kHz and pass the numpy array (already done in `reel/transcribe.py`).
- **Repeated words and false starts slip through.** A whole-file transcript often merges a false start ("The JD— The JD Generator") into one clean line. Run `bursts`, which re-transcribes short windows around every cut. Also listen to each cut. The JD reel's first version shipped with "JD" said twice at 0:07 and a repeat at 0:36; the bursts check is how they were found.
- **Whisper mishears a word** (e.g. "standboard" for "standard"). Compare the probabilities of the candidate words with a prompted decode before changing a caption. Never "fix" a caption to the script if the speaker said something else; ask the user.
- **Python 3.13+ has no wheels for ctranslate2.** Use Python 3.12 (the setup script does).

## HyperFrames
- **Lint errors / blank scenes.**
  - Every timed element needs `data-start`, `data-duration`, `class="clip"` and a unique id.
  - Never put a `<video>` inside a timed wrapper.
  - Animate the cursor with `x`/`y` transforms, not `left`/`top`.
  - Never let two tweens animate the same property at the same time.
  - `.rim` starts at opacity 0.
- **Tweens don't move after editing times.** In the JD v2 recut, a regex that remapped times silently failed, so every scene rendered blank. Author times directly on the final cut and run `check` plus a few `snapshot --at` frames after every compose.
- **The render fails with ENOENT or "no space".** The system temp drive filled up (renders write gigabytes of frames). `python -m reel render` points TMP/TEMP/TMPDIR at `work/_tmp`. Keep at least 10 GB free there.
- **`--gpu` / `--browser-gpu` didn't speed up the render.** On the Windows laptop the browser fell back to software. Use the defaults: `--crf 14 --video-frame-format jpg -w 3`. On Apple Silicon, try `--gpu` once and keep it only if it's faster.
- **UI cards touched the right safe zone.** Cards are 860×960 at x=100, y=330; don't widen them.

## Audio
- **The voice is hard to hear under the music** (Zeyad's note on JD v1). Raise the voice or lower the music bed. Aim for voice ≥ 12–13 LU above music, duck about 12 dB. `mix_report.md` prints both.
- **A click at the music splice.** Splice only on beat-grid points with a short crossfade (≈ 36 ms). `beats` finds the grid.
- **The logo hit sounds soft.** A slow swell doesn't read as a hit. Use `impact-deep-heartbeat.wav` on a beat, with the deep whoosh lined up to its peak.
- **Mixkit MP3s peak above 0 dBFS.** The mix sets the bed level with `music.base_db` (or `target_separation_lu`) and the master limiter catches peaks; check `mix_report.md` for true peak.

## Screen capture (isolated demo)
- **The demo frontend container hangs compiling SCSS.** Run Vite on the host from a copy of the frontend, with `VITE_API_PROXY_TARGET=http://127.0.0.1:8003 npx vite --port 5175 --strictPort --host localhost`.
- **The JD "Approve" button does nothing.** The dialog needs the "I have reviewed this content" checkbox ticked first.
- **Version history shows one version.** Create a second version first; the version selectors are buttons, not a dropdown.
- **AI output doesn't match the role.** The demo runs `AI_PROVIDER_MODE=recorded`, and the recorded fixtures only match some roles (e.g. Product Manager works; HR Business Partner returned marketing content).
- **The verification code isn't found.** Mailpit codes look like `XXXX-XXXX`.
- **The session expired mid-capture.** Log in fresh at the start of every run.
- **The manifest was lost on a crash.** It is now written after every snapshot.
- **An email stayed readable after blurring.** Blur isn't enough at 4K. Fill the line with the panel's background colour through a feathered mask with an opaque core (`hf_kit` redaction).
- **Git Bash rewrote `/jd` into a Windows path.** Build URLs in Python, not in shell strings.

## Machine
- **The C: drive filled up mid-render.** Keep caches and temp files on the repo's drive (see above). Delete old `work/<slug>/render` frames after finalize.
- **Hardware encoding.** Use it for intermediates only: `h264_videotoolbox` on a Mac, `h264_amf`/`h264_qsv` on Windows. The delivery encode is always libx264 High CRF 17.
