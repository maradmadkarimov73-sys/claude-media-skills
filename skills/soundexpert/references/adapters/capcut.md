> Read when: the user edits in CapCut (desktop or mobile) and wants the designed sound in.

# CapCut

CapCut has **no official import format or scripting API** for timelines (no OTIO/XML/EDL
import). Two paths:

## 1. Stem (recommended, always works)

1. Render the cue sheet to one WAV with `scripts/se.py mix` (for per-bus stems, render
   once per bus with the other buses muted, if `mix` has no stem option), levelled to the target.
2. In CapCut: Import → the WAV → drag to the audio track at **00:00**. Turn the original
   clip's audio down or keep only dialogue.
3. Ask the user to export with "Audio: AAC 320 kbps" if offered; re-measure the exported
   file with `scripts/se.py loudness` (CapCut re-encodes).

Give the user stems per bus if they want to rebalance inside CapCut (Volume per clip,
Fade in/out sliders per clip).

## 2. Draft writing (advanced, fragile)

The community libraries **pyJianYingDraft** (JianYing/CapCut China) and **pyCapCut**
create new drafts with audio segments at given times (`AudioMaterial` +
`AudioSegment(material, trange(start, duration), volume=…)`), saved into CapCut's drafts
folder. Limits (Dec 2026): newer CapCut builds encrypt `draft_content.json`, so editing
existing drafts fails; creating new drafts works on supported versions only; pyCapCut is
mid-migration. Use only when the user asks for editable clips and accepts the risk; back up
the drafts folder first.

## Placement rules still apply

If the user places clips by hand from your list, give a table: `cue · file · start
(hh:mm:ss.ff) · volume dB · fade in/out` computed with the `otio.md` rule, sorted by time.
