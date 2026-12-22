# Audio licences — Gattai reels

Source: **Mixkit (mixkit.co)** only. No Pixabay. No account, sign-up, login or payment was used for any file.
Downloaded 2026-12-21 with plain `curl` (the same file URL Mixkit's own "Download" button returns, without logging in).

## Licence summary

Pages read:
- https://mixkit.co/license/ (index; the licence texts load from the URLs below)
- https://mixkit.co/license/modal/musicFree/ → **Mixkit Stock Music Free License** (anchor https://mixkit.co/license/#musicFree)
- https://mixkit.co/license/modal/sfxFree/ → **Mixkit Sound Effects Free License** (anchor https://mixkit.co/license/#sfxFree)
- https://mixkit.co/terms/ (User Terms referenced by both licences)

| Question | Stock Music Free License | Sound Effects Free License |
|---|---|---|
| Commercial use in social videos / online ads | **Allowed.** Listed: Podcasts, Social Media video posts, Online marketing ads, Educational, YouTube videos* | **Allowed.** Listed: YouTube, social media posts, online ads, commercial projects, film, games, TV/radio, CD/DVD |
| Not allowed | CDs/DVDs, TV & radio broadcast, video games; remixing into a music-only track; claiming as own; registering on any rights-management service | Redistributing the item on its own / as stock / in a tool or template; claiming as own; registering on any rights-management service |
| Attribution required? | No. The licence text asks for no credit, and Mixkit's site metadata says items can be used "without attribution". | No (same) |
| Account needed? | No. Direct download works without logging in. | No |
| Content ID | *"If you receive a claim, please forward the details to team@mixkit.co for assistance."* The licence bans anyone from registering the tracks with Content ID, but YouTube/Instagram matching is still possible. If a claim arrives, send it to Mixkit and keep this file as proof. | Registering SFX on Content ID is also forbidden; claims are unlikely |

Practical notes: do not post a track on its own (it must sit under the video). Do not use the music in a TV broadcast version of the reels.

## Music — `assets/music/`

All tracks: licence = Mixkit Stock Music Free License. "Page URL" is the Mixkit listing where the track appears. Mixkit has no individual pages for music tracks; each one is a card in the tag listing, and its Download button returns the direct file URL. The card tags list no vocals for any track, so all are instrumental by tag. Each still needs a listen to confirm.
Loudness = integrated EBU R128 (ffmpeg `ebur128`, true-peak on).

| File | Title | Artist | Mixkit ID | Page URL | Direct file URL | Duration (s) | Loudness | Tags (from card) |
|---|---|---|---|---|---|---|---|---|
| close-up.mp3 | Close Up | Michael Ramir C. | 1167 | https://mixkit.co/free-stock-music/tag/corporate/ | https://assets.mixkit.co/music/1167/1167.mp3 | 95.11 | I -16.0 LUFS, LRA 4.1, TP 0.0 dBFS | Corporate, Rhythmic Underscore, Positive, Futuristic, Bass, Drums, Technology |
| ramp-it-up.mp3 | Ramp It Up | Ahjay Stelino | 69 | https://mixkit.co/free-stock-music/tag/technology/ | https://assets.mixkit.co/music/69/69.mp3 | 102.13 | I -10.4 LUFS, LRA 12.9, TP +0.5 | Rhythmic Underscore, Corporate, Positive, Futuristic, Bass, Drums |
| new-bass-01.mp3 | New Bass 01 | Lily J | 720 | https://mixkit.co/free-stock-music/tag/technology/ | https://assets.mixkit.co/music/720/720.mp3 | 96.00 | I -18.1 LUFS, LRA 14.5, TP +0.3 | Underscore, Positive, Futuristic, Bass, Drums, Technology |
| uplifting-bass.mp3 | Uplifting Bass | Lily J | 726 | https://mixkit.co/free-stock-music/tag/technology/ | https://assets.mixkit.co/music/726/726.mp3 | 96.00 | I -11.8 LUFS, LRA 8.5, TP +0.6 | Ambient, Electronic, Atmospheric, Positive, Bass, Drums, Melodic |
| coffee-or-tea.mp3 | Coffee or Tea | Michael Ramir C. | 1168 | https://mixkit.co/free-stock-music/tag/technology/ | https://assets.mixkit.co/music/1168/1168.mp3 | 124.83 | I -16.8 LUFS, LRA 5.2, TP +0.1 | Electronica, Positive, Futuristic, Bass, Drums |
| cat-walk.mp3 | Cat Walk | Arulo | 371 | https://mixkit.co/free-stock-music/tag/technology/ | https://assets.mixkit.co/music/371/371.mp3 | 123.99 | I -11.9 LUFS, LRA 11.5, TP +0.4 | House, EDM, Driving, Positive, Fashion, Technology |
| talent-in-the-air.mp3 | Talent in the Air | Diego Nava | 473 | https://mixkit.co/free-stock-music/tag/corporate/ | https://assets.mixkit.co/music/473/473.mp3 | 114.11 | I -12.1 LUFS, LRA 4.3, TP +0.7 | House, EDM, Driving, Positive, Melodic |
| better-times-are-coming.mp3 | Better Times are Coming | Alejandro Magaña (A. M.) | 173 | https://mixkit.co/free-stock-music/tag/technology/ | https://assets.mixkit.co/music/173/173.mp3 | 100.08 | I -12.3 LUFS, LRA 3.5, TP +0.4 | Synthpop, Synthwave, Confident, Motivational |
| motivating-mornings.mp3 | Motivating Mornings | Ahjay Stelino | 33 | https://mixkit.co/free-stock-music/tag/corporate/ | https://assets.mixkit.co/music/33/33.mp3 | 96.20 | I -9.9 LUFS, LRA 8.4, TP +0.3 | Corporate, Propulsive, Driving, Brass, Motivational |
| running-out-of-time.mp3 | Running Out of Time | Ahjay Stelino | 77 | https://mixkit.co/free-stock-music/tag/corporate/ | https://assets.mixkit.co/music/77/77.mp3 | 96.46 | I -10.1 LUFS, LRA 3.2, TP +0.5 | Corporate, Confident, Electric Guitar, Motivational |
| its-love.mp3 | It's Love | Michael Ramir C. | 834 | https://mixkit.co/free-stock-music/tag/corporate/ | https://assets.mixkit.co/music/834/834.mp3 | 96.63 | I -11.5 LUFS, LRA 7.9, TP +0.5 | Corporate, Electronica, Uplifting, Relaxed, Motivational |

Note: most tracks true-peak above 0 dBFS (MP3 inter-sample peaks). Normalise and limit them before ducking under the voice. The music bed usually sits around -28 to -32 LUFS under speech.

## Sound effects — `assets/sfx/`

All SFX: licence = Mixkit Sound Effects Free License. Page URL = the Mixkit category page where the item was picked. Direct file = the full-quality file from Mixkit's download button (WAV where offered, MP3 for 2354 and 1143).

| File | Use | Title | Mixkit ID | Page URL | Direct file URL | Duration (s) |
|---|---|---|---|---|---|---|
| click-clear-mouse.wav | UI click 1 | Clear mouse clicks | 2997 | https://mixkit.co/free-sound-effects/click/ | https://assets.mixkit.co/active_storage/sfx/2997/2997.wav | 1.05 |
| click-mouse-close.wav | UI click 2 | Mouse click close | 1113 | https://mixkit.co/free-sound-effects/click/ | https://assets.mixkit.co/active_storage/sfx/1113/1113.wav | 1.38 |
| click-modern-box-check.wav | UI click 3 (tick) | Modern click box check | 1120 | https://mixkit.co/free-sound-effects/click/ | https://assets.mixkit.co/active_storage/sfx/1120/1120.wav | 0.24 |
| typing-short-electronic.wav | Keyboard typing (short) | Typing on an electronic device | 1376 | https://mixkit.co/free-sound-effects/typing/ | https://assets.mixkit.co/active_storage/sfx/1376/1376.wav | 3.88 |
| typing-soft-digital-keyboard-long.wav | Typing (long, trim as needed) | Soft typing on a digital keyboard | 1396 | https://mixkit.co/free-sound-effects/typing/ | https://assets.mixkit.co/active_storage/sfx/1396/1396.wav | 26.21 |
| whoosh-fast-small-sweep.wav | Text-reveal whoosh 1 | Fast small sweep transition | 166 | https://mixkit.co/free-sound-effects/swoosh/ | https://assets.mixkit.co/active_storage/sfx/166/166.wav | 0.78 |
| whoosh-quick-swoosh-accent.wav | Text-reveal whoosh 2 | Quick swoosh accent | 1464 | https://mixkit.co/free-sound-effects/swoosh/ | https://assets.mixkit.co/active_storage/sfx/1464/1464.wav | 1.10 |
| riser-cinematic-trailer-2s.wav | Riser | Cinematic trailer riser | 790 | https://mixkit.co/free-sound-effects/riser/ | https://assets.mixkit.co/active_storage/sfx/790/790.wav | 2.57 |
| chime-confirmation-tone.wav | "Generation complete" chime | Confirmation tone | 2867 | https://mixkit.co/free-sound-effects/notification/ | https://assets.mixkit.co/active_storage/sfx/2867/2867.wav | 1.30 |
| chime-positive-notification.wav | Alt. chime | Positive notification | 951 | https://mixkit.co/free-sound-effects/notification/ | https://assets.mixkit.co/active_storage/sfx/951/951.wav | 2.80 |
| pop-explainer-light-whoosh.wav | Upload / pop | Explainer video pops whoosh light pop | 3005 | https://mixkit.co/free-sound-effects/pop/ | https://assets.mixkit.co/active_storage/sfx/3005/3005.wav | 0.18 |
| pop-message-alert.mp3 | Upload / pop alt. | Message pop alert | 2354 | https://mixkit.co/free-sound-effects/notification/ | https://assets.mixkit.co/active_storage/sfx/2354/2354.mp3 | 1.07 |
| toggle-quick-switch-click.wav | Toggle / switch | Quick switch click | 2582 | https://mixkit.co/free-sound-effects/switch/ | https://assets.mixkit.co/active_storage/sfx/2582/2582.wav | 1.04 |
| impact-movie-logo-intro.wav | Logo reveal boom 1 | Movie logo intro impact | 2900 | https://mixkit.co/free-sound-effects/impact/ | https://assets.mixkit.co/active_storage/sfx/2900/2900.wav | 8.97 |
| impact-cinematic-whoosh-deep.mp3 | Logo reveal boom 2 | Cinematic whoosh deep impact | 1143 | https://mixkit.co/free-sound-effects/impact/ | https://assets.mixkit.co/active_storage/sfx/1143/1143.mp3 | 4.08 |
| impact-deep-heartbeat.wav | Sub-bass thump (alt.) | Deep heartbeat impact | 498 | https://mixkit.co/free-sound-effects/impact/ | https://assets.mixkit.co/active_storage/sfx/498/498.wav | 3.47 |
| transition-technology-slide.wav | Transition swoosh | Technology transition slide | 3120 | https://mixkit.co/free-sound-effects/transition/ | https://assets.mixkit.co/active_storage/sfx/3120/3120.wav | 1.65 |

Sanity check: ffprobe shows an audio stream in every file (music: MP3 44.1 kHz stereo; SFX: PCM 16/24-bit or MP3, 44.1 kHz stereo). Two `.wav` requests (2354, 1143) returned HTTP 403. Those bad files were deleted and replaced with the MP3 that Mixkit's download button serves.

SFX were picked by title and category, not by ear. Audition them before the final mix. The impact files carry long cinematic tails (2900 runs 9 s), so trim or fade them.
