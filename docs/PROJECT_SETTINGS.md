# House settings for Gattai reels

These settings were fixed by Zeyad for the first reels (December 2026). Every new reel uses them unless Zeyad or Islam says otherwise.

| Setting | Value |
|---|---|
| Format | 9:16, 1080×1920, 30 fps, H.264 High, yuv420p, BT.709 tags, AAC 48 kHz 320 kbps, faststart. No 16:9 version. |
| Length | As long as the script needs. Every scripted line stays; only silences, fillers, repeats and false starts are cut. |
| Captions | English only, 2–4-word static groups (no karaoke), Inter SemiBold, safe zone respected. Checked word by word against the audio. |
| Lower-thirds | None. |
| Audio | iPhone audio only (no external mic). Voice cleaned (HPF 80 Hz, denoise, EQ, 3:1 compression). Music ducked about 10–12 dB under speech. Final −14 LUFS integrated, true peak ≤ −1.5 dBTP. |
| Music / SFX | Free, commercially licensed. Mixkit first. YouTube Audio Library second (needs a sign-in, so ask first). **No Pixabay Music** (it causes Content ID claims). Log every track in the reel's `notes.md`. See `docs/MUSIC_LICENCES.md`. |
| Colour | iPhone HLG HDR → Rec.709 with tone-map **setting C** (chosen from `docs/HDR_TEST_SHEET.png`): `zscale=t=linear:npl=203:tin=arib-std-b67:pin=bt2020:min=bt2020nc,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv`, then the house grade `eq=contrast=1.06:saturation=0.9:gamma=0.98,colorbalance=bs=0.03:bm=0.01:rh=-0.01,unsharp=5:5:0.6:5:5:0`. |
| Presenter framing | Footage is native portrait. Crop A = mid-shot, crop B = tight punch-in; alternate them at jump cuts so each cut reads as a size change. Exact crop boxes per reel in `reel.yaml`. |
| Brand | Navy `#010F23`, teal `#04988E` → `#00B79F` → `#00CCAC`, ink `#F8FAFC`, Inter. See `brand/BRAND.md`. |
| Safe zone | Text and graphics stay clear of the **top 220 px, right 120 px and bottom 250 px** (Instagram UI), and never cover the presenter's face. Footage may run underneath. |
| End card | Centred logo + the script's own CTA line + pill "gattai.ai · Book a demo", held 1.5 s, with the deep logo hit on a music beat. (The website's real button says "Try Gattai free"; Zeyad decides the pill wording.) |
| B-roll | Real Gattai UI only, never mock-ups. Captured from the isolated local demo with fictional data, or from the public website read-only. See `capture/README.md`. |
| Presenters | Islam (male) and Logine (female). |

## Footage map for the first five scripts

| Reel | Camera file | Status |
|---|---|---|
| 01 JD Generator | `IMG_0677.MOV` | Delivered (v2, 46.6 s) |
| 02 OMA | `IMG_0683.MOV` + `IMG_0684.MOV` | Delivered (50.0 s) |
| 03 Avatar Recruiter | `IMG_0686.MOV` | Not started. The demo shows this module as "Coming soon". |
| 04 The Future of HR Has Arrived | `IMG_0637.MOV` | Delivered (93.6 s) |
| 05 How Gattai Changes Lives | `IMG_0688.MOV` | Not started |

Shot plans for all five are in `docs/PLAN_5_REELS.md`. Its §1 lists lines spoken differently from the script.
