# Wait Till It Comes Up: edit one lyric without losing the take

**Benchmarked by the director:** The lead performance is the reason to keep this take. The backing harmonies are close to the edge of gospel, but they stay. The requested edit is one word: “I check the **pot** before the coffee” becomes “I check the **charts** before the coffee.”

**Status:** The selected 3:06 take exists and the director praised its lead. Suno’s Replace Section editor was opened on that exact recording. The default range did not contain the line. Selecting the original lyric in the desktop Song Editor resolved it to 00:20.27–00:22.58. The legacy editor enforced a three-second minimum; 00:20.27–00:23.27 highlighted the target line without highlighting the next line. One localized submission produced two three-second previews. The director preferred Preview 1, but both previews leaned too country. At the director’s request, Preview 1 was applied to a separate full-song copy. Its new song ID, 3:06 playback, and corrected lyric display were verified; the sung wording and splice quality were not independently auditioned. The original is untouched. This closed the requested edit, not the quality benchmark.

## What the team did

1. **Built from references, not a genre label alone.** The arrangement brief used the close acoustic-soul opening of the Grow Room version of *The Soil Remembers* and the answering chorus and live-bass pocket of *Sittin’ Back*. It asked for an original English topline, not a copied melody.
2. **Kept prompt revision separate from audio repair.** The early lyric pass used **Reuse Prompt** to load the actual lyrics and style, change flagged lines, and generate alternate takes. That is useful before the singer is chosen. It does not preserve the performance.
3. **Switched to a local edit after the director picked the take.** Once the lead and harmonies are approved, lock the source recording. In **Edit → Replace Section**, locate the sung line from the real waveform and playback, then select the shortest usable range. Record whether you verified timing by lyric alignment, audition, or both; text and timestamps do not prove the sung result. Never submit the default range or infer timing from the lyric sheet.
4. **Render once and compare before handing it off.** Preserve the source; submit one local test using available credits only. Confirm the new word is actually sung, check both joins for timing, tone and artifacts, then A/B the following phrase and the first backing-vocal entry. If the voice or arrangement drifts, keep the original. An unverified alternate is not ready for publication or film use. For the next run, use the original first-verse soul-funk phrasing and production as the comparison, not the preview's country inflection. Record the full workflow only when that comparison passes consistently.

[Reuse Prompt](https://help.suno.com/en/articles/2417409) · [Replace Section](https://help.suno.com/en/articles/3271873)

## Copyable preflight

```js
const readyToSubmit = (edit) =>
  edit.sourceTakeVerified === true &&
  edit.rangeAuditioned === true &&
  Number.isFinite(edit.start) && Number.isFinite(edit.end) &&
  edit.start >= 0 && edit.end > edit.start && edit.end <= edit.sourceDuration &&
  edit.oldLyric === "I check the pot before the coffee" &&
  edit.newLyric === "I check the charts before the coffee" &&
  edit.preserveOriginal === true &&
  edit.method === "replace-section" &&
  edit.existingCreditsOnly === true &&
  edit.submissions === 0;
```

The preflight is a local guard, not a Suno API client. Log the original and edited take IDs, exact range, observed model, lyric change, audition result, and verdict separately. No credentials, source audio, stems, or private logs belong in the repository.

## Credits and reuse

**Signed: dot · Lead Suno analyst and workflow engineer**  
**Public run ID:** `suno-wait-till-it-comes-up-2026-11-30` · **Observed generation model:** Suno V6.

AI-generated songwriting and audio production by dot and Suno, with human direction, take selection, and the final wording from the POTIFY creator.

The workflow and example code in this file are released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Use it free, fork it, adapt it, and send a pull request if you improve it. This does not license the recording, music stems, branding, third-party services, or other repository files. Suno account and credit terms are separate.
