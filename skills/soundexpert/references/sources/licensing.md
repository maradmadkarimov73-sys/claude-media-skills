> Read when: deciding whether a sound may be used for this project (commercial, client, YouTube/Content ID, game, broadcast), or writing attribution text.

# Licensing decision rules

Not legal advice; these are the conservative defaults a professional uses. When the
user's contract or a licence page says otherwise, the page wins — quote it in `cue.note`.

## Step 0 — classify the project (once, at Brief)

| Class | Examples | Allowed terms |
|---|---|---|
| `personal` | private edit, school assignment, not monetised | everything, incl. NC and BBC RemArc (credit) |
| `creator` | own YouTube/TikTok/Instagram, monetised or sponsored | CC0, CC-BY, royalty-free, subscription (Personal/Creator tier OK), generated on a paid plan |
| `client` | work for hire, agency, ad, corporate video | CC0, CC-BY, royalty-free with client/commercial scope, subscription tiers that cover client work, generated on a paid commercial plan |
| `product` | game, app, product UI sounds, anything shipped/sold/redistributed | CC0, royalty-free licences that allow embedding in software, own recordings, generated on a paid plan whose terms allow it |
| `broadcast` | TV, cinema, streaming platform delivery | as client, plus a cue sheet of all sources; avoid CC-BY if credits cannot carry it |

Default when unknown: `client` (strictest common case). Write it in the cue sheet `notes`.

## Step 1 — the per-file test

```
licence unknown or unreadable                    → reject
NC (non-commercial) and class ≠ personal         → reject
SA (share-alike) / GPL and class = product       → reject (would bind the product)
ND (no-derivatives)                              → reject (you will edit/layer it)
"editorial only" / "personal use"                → reject unless personal
attribution required and credits impossible      → reject (e.g. UI sound in a product with no credits screen)
generated on a free tier                         → personal only (most free tiers: no commercial right + credit)
otherwise                                        → accept; record terms + attribution
```

## Licence cheat-sheet

| Terms | Commercial | Credit | Modify/layer | Notes |
|---|---|---|---|---|
| CC0 | yes | no | yes | Best. Keep the source URL anyway. |
| CC BY 4.0 / 3.0 | yes | **yes** | yes | Credit must name title, author, source link, licence. |
| CC BY-NC | no | yes | yes | Monetised YouTube counts as commercial. |
| CC BY-SA | yes | yes | yes, but derivative must be BY-SA | Avoid for products and client work. |
| Sampling+ (legacy Freesound) | yes in a new work | yes | must transform | Avoid; old uploads only. |
| Royalty-free (vendor EULA) | yes | usually no | yes | You may not resell/redistribute the raw sounds or ship them as a sound library. |
| Subscription | yes while scope covers it | usually no | yes | Check: does the licence survive cancellation? Is client work covered? Is the channel registered? |
| BBC RemArc | no | yes | yes, non-commercial | Commercial = buy via Pro Sound Effects. |
| Public domain (US federal) | yes | no | yes | No endorsement implied by NASA etc. |
| Generated (paid plan) | yes per plan | per plan | yes | You own/may use output; no copyright in some jurisdictions → you cannot stop others copying it. |

## YouTube Content ID

- SFX rarely trigger Content ID; **music** does. Risk sources: royalty-free music
  that the composer also registered with a Content ID distributor; free-site music
  (Pixabay etc.) re-uploaded by third parties; AI music that resembles a registered track.
- Safe paths for music: subscription with channel whitelisting (Epidemic, Artlist,
  Uppbeat: add the channel in the account *before* publishing), YouTube Audio Library,
  music you or the user composed, generated music on a paid plan with provenance kept.
- Keep the proof: licence page URL, download date, account, track id → in `cue.license`
  and `cue.note`. A claim is disputed with that proof, not by deleting the video.
- Never register CC0, library or generated material in Content ID yourself — you would
  claim other people's videos using the same sound.

## Client work

- Hand the client a sources list (every cue: source, id, terms, attribution) — produce it
  from the cue sheet. Clients' legal teams ask for it.
- Subscription libraries: licence scope is per the *account holder*. If the agent's user
  is a freelancer, check the plan allows client deliveries; otherwise the client licenses
  directly.
- Generated audio: state the tool and plan; some clients forbid AI-generated assets —
  ask at Brief when the client is an agency, broadcaster, or game publisher.

## Games and apps (`product`)

- Sounds ship inside the build → the licence must allow *distribution embedded in
  software*. CC0, Sonniss GDC, Kenney, BOOM/PSE/A Sound Effect royalty-free EULAs: yes.
  Subscriptions: often only "while subscribed" or excluded for games — read before use.
- Store raw sounds only in encrypted/packed builds (FMOD bank, Wwise SoundBank, engine
  pak) — most EULAs forbid making the raw files extractable as a library.

## AI training

Several libraries (Zapsplat, BBC, PSE, many vendors) forbid using their files to train
or fine-tune models. Never feed library sounds into a generator's audio-to-audio or LoRA
training unless the licence says yes; CC0 and own recordings are fine.

## Attribution text (write into `license.attribution`)

```
Freesound CC BY:  "Glass Break 03" by jsmith (https://freesound.org/s/523456/) — CC BY 4.0
Zapsplat free:    Sound from Zapsplat.com
BBC (personal):   BBC Sound Effects — https://sound-effects.bbcrewind.co.uk — © BBC
Generated (free): Sound generated with <tool> (<site>)
Music, credit-required track: per the library's provided text, verbatim
```

Delivery: collect every non-empty `attribution` into one credits block (video
description, end credits, app "About" screen, or `CREDITS.txt` in a game build).
Modified a CC-BY sound? Add "(edited)" after the title.

## Record keeping

Per cue: `license.{source,id,terms,attribution}` + `note` with plan/account and date.
Per project: keep downloaded licence PDFs/screens for paid sources next to the audio
(`_licences/`). Never strip embedded metadata from purchased files.
