---
name: verify-captions
description: Check that a reel's captions match exactly what the presenter says, and that no repeated words or false starts remain at the cuts. Use after every finalize, after any recut, and whenever the user asks whether the audio or captions are right.
---

# Verify captions against the audio

The user may not be able to judge the audio themselves. This check is how you know. Never report "verified" without running it.

1. **Re-transcribe the final mix:** `python -m reel qa-captions <slug>`. Every caption is compared with the words spoken in its time window, and mismatches are listed in `work/<slug>/qa/`.
2. **Check every cut:** `python -m reel bursts <slug>` re-transcribes about 1.5 s on each side of every cut on its own. Look for:
   - a word said twice ("the JD, the JD");
   - a cut-off syllable;
   - a false start ("This is— this isn't").
3. **Resolve each mismatch:**
   - **Whisper mishearing** (accent, e.g. "standboard" vs "standard"): compare the candidate words' probabilities with a prompted decode. If the speaker clearly said the script word, keep it and note it in `notes.md`.
   - **Speaker said something different from the script:** caption what was said, and tell the user. Never silently caption the script.
   - **Real repeat at a cut:** move the segment edge in `reel.yaml` to the clean take, then rebuild (presenter → compose → render → mix → finalize) and run this check again.
4. **Report to the user, in a line or two:**
   - how many captions you checked;
   - how many matched;
   - each intentional difference and why;
   - the times you re-checked at the cuts.
