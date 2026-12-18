> Read when: choosing where to search for a sound or music bed, or scripting a search against a library API.

# Sound libraries (checked December 2026)

Licence terms change. Before shipping commercial work, open the linked licence page once per project and note the date in `cue.note`. Ids in the first column are the `license.source` values.

## Pick fast

| Need | Go to, in order |
|---|---|
| Free, commercial, no credit, scriptable | Freesound with `license:"Creative Commons 0"` → Kenney (UI/game) → Sonniss GDC bundles (local) |
| Free, commercial, credit OK | Freesound CC-BY → Zapsplat (free tier) → OpenGameArt |
| Free, no account, no credit, manual | Pixabay SFX → Mixkit |
| Pro realism (cars, guns, doors, ambiences) | Pro Sound Effects / BOOM / A Sound Effect libraries / Soundly Pro (paid) |
| YouTube creator with Content-ID safety for music | Epidemic Sound or Artlist (channel whitelisting) → Uppbeat → YouTube Audio Library |
| Game UI / retro | Kenney (CC0) → procedural synth (`generators/procedural.md`) |
| Archival / period / nature | BBC Sound Effects (non-commercial only, unless licensed via Pro Sound Effects) |

## Free sources

| id | Licence | Commercial | Attribution | API / automatable | Best for |
|---|---|---|---|---|---|
| `freesound` | Per sound: CC0, CC BY 4.0, CC BY-NC 4.0 (older uploads: CC BY 3.0 / BY-NC 3.0, Sampling+) | CC0, BY: yes · NC: no | BY: yes, per sound | **Yes**, REST APIv2 (below) | Everything; 600k+ sounds; field recordings, foley, oddities. Quality varies — sort by rating. |
| `bbc` | RemArc licence: personal, educational, research only | **No** (commercial licence via Pro Sound Effects) | Yes ("BBC Sound Effects") | No official API; manual download at sound-effects.bbcrewind.co.uk | ~33k archival sounds: nature, vehicles, period UK, ambiences. Use for drafts/education only. |
| `sonniss-gdc-<year>` | Sonniss GDC bundle licence: royalty-free, commercial, no attribution; no resale/redistribution of raw files | Yes | No | Bulk download (each year ~7–30 GB; 2026: 347 files, 7.5 GB) → index locally | Pro-grade game/film SFX from real vendors. Download all years once, build a local index. |
| `zapsplat` | Standard licence (free account) / Gold (paid) / some CC0 | Yes | Free: yes ("Sound from Zapsplat.com"); Gold: no, for files downloaded while Gold | No public API | 150k+ SFX, consistent quality, good cartoon/UI/foley. |
| `pixabay` | Pixabay Content License | Yes | No | Pixabay API covers images/video; audio not exposed — manual | Quick free SFX and music, no account. Music may hit Content ID — keep the download page link. |
| `mixkit` | Mixkit Sound Effects Free License (Envato) | Yes | No | No | Small curated free set: UI, transitions, game. |
| `kenney` | CC0 | Yes | No (appreciated) | Zip packs from kenney.nl | UI clicks, interface, impact, RPG, sci-fi, casino packs. Clean, short, game-ready. |
| `opengameart` | Per asset: CC0, CC-BY, CC-BY-SA, GPL, OGA-BY | Depends | Depends (SA/GPL impose terms on the work — avoid for closed products) | Site search only | Game SFX and chiptune. |
| `youtube-audio-library` | YouTube Audio Library terms | Yes in YouTube videos; read track terms elsewhere | Some music tracks require credit text | No (YouTube Studio → Audio Library) | Music + SFX safe on YouTube. |
| `uppbeat` | Uppbeat licence; free tier with credits + credit line, Premium without | Yes | Free: credit in description | No | Creator music beds with Content-ID clearance codes; some SFX. |
| `nasa` / public-domain archives | US federal works: public domain | Yes | No (no endorsement implied) | nasa.gov audio, archive.org (check each item's rights) | Rocket, mission, space-comms, period radio. |
| `99sounds` / `freetousesounds` free packs | Royalty-free per pack licence | Usually yes | Usually no — read the pack's text file | Zip packs | Designed hits, cinematic, field recordings. |
| `soundly-free` | Soundly EULA | Yes | No | Soundly app (desktop) | 3,000+ pro sounds in the free tier, plus local library search. |

## Paid sources

| id | Licence model | Commercial | API / automatable | Best for |
|---|---|---|---|---|
| `epidemic` | Subscription (Personal / Creator / Pro / Business); channel whitelisting for Content ID | Yes, per plan scope (Personal excludes client work) | **Yes**: Epidemic Sound API (free tier for prototyping only; paid to go live) — 250k SFX, 55k tracks | Creator music + SFX with Content-ID clearance. |
| `artlist` | Subscription; assets downloaded during subscription stay licensed for projects made then | Yes (Pro/Teams for client work) | Music API only; SFX manual | Music beds, cinematic SFX. |
| `soundly-pro` | Subscription (24 h pass, monthly, multi-user) | Yes | App search; no public API | Fast pro search across a large cloud library + your local files. |
| `pro-sound-effects` | Perpetual or subscription libraries (Core, Hybrid, BBC commercial) | Yes | Delivered as files with UCS-style metadata | Broadcast/film-grade coverage; the commercial path for BBC sounds. |
| `boom` | Perpetual per library, royalty-free, per-seat pricing | Yes | Files with metadata | Designed cinematic, weapons, magic, vehicles, ambiences. |
| `asoundeffect` | Marketplace of indie libraries; per-library licence, most royalty-free single-user | Yes | Site search across ~800k sounds; files with metadata | Niche specifics (one exact vehicle, one exact creature). |
| `splice` | Subscription credits; royalty-free samples for use in new works, not as standalone sound libraries | Yes, inside a new work | Splice app | Musical one-shots, risers, impacts, transitions, loops. |
| `envato-elements` | Subscription; each download registered to one project | Yes, per registered project | No | Large mixed SFX/music catalogue. |
| `storyblocks` / `motion-array` | Subscription | Yes, per plan | No | Mixed stock bundles. |
| `soundsnap` | Subscription/credits | Yes | Partner API on request | 500k+ SFX, good search. |

## Freesound API (the one free, scriptable, commercial-capable source)

Get a key: freesound.org/apiv2/apply (free). Put it in `FREESOUND_API_KEY`. Never print the key.

```bash
# Search: CC0 only, 0.3–2 s, ≥3.5 stars, WAV/FLAC, sorted by rating
curl -sG "https://freesound.org/apiv2/search/" \
  --data-urlencode 'query=whoosh fast air' \
  --data-urlencode 'filter=license:"Creative Commons 0" duration:[0.3 TO 2] avg_rating:[3.5 TO *] type:(wav OR flac)' \
  --data-urlencode 'fields=id,name,tags,license,username,duration,samplerate,channels,avg_rating,num_downloads,previews,url' \
  --data-urlencode 'sort=rating_desc' --data-urlencode 'page_size=20' \
  --data-urlencode "token=$FREESOUND_API_KEY"
```

- Endpoint: `GET /apiv2/search/` (the older `/apiv2/search/text/` still answers and redirects).
- `filter` is Solr syntax: `tag:metal` (singular), `duration:[0.1 TO 0.5]` (`TO` uppercase, open end only as `*`), `type:(wav OR aiff)`, `samplerate:48000`, `channels:1`, `num_downloads:[100 TO *]`, `license:"Attribution"`.
- Licence strings: `"Creative Commons 0"`, `"Attribution"`, `"Attribution NonCommercial"`. Commercial work: CC0 or Attribution only.
- `sort`: `score` (default), `rating_desc`, `downloads_desc`, `duration_asc`, `created_desc`, …
- `page_size` max 150. Always set `fields` (else extra requests per sound).
- Audio-descriptor filters help: `single_event:true` (one-shots), `loopable:true` (beds/loops), `reverbness:false` (dry), `brightness:[60 TO *]`, `log_attack_time:[* TO -1.5]` (sharp attack).
- **Find more like a good hit:** `similar_to=<sound_id>&similarity_space=laion_clap` — best way out of a dead end.
- `group_by_pack=1` stops one uploader's pack flooding results.
- `gen_ai_preference` field: the uploader's stance on AI use; irrelevant to using the sound in a video.
- **Previews** (`previews["preview-hq-mp3"]`, ~128 kbps) need only the token — use for audition. **Originals** (`/apiv2/sounds/<id>/download/`) need OAuth2 (Bearer token from a user authorisation) — for final files, or download originals manually on the site while logged in.
- Limits: 60 req/min, 2,000/day; originals 30/min, 500/day. HTTP 429 when exceeded.
- Licence record: `license.source: "freesound"`, `id: <id>`, `terms` from `license` (`CC0` | `CC-BY-4.0` | `CC-BY-3.0` | `CC-BY-NC-…`), `attribution: "\"<name>\" by <username> (https://freesound.org/s/<id>/) — CC BY 4.0"`.

## Local libraries (bundles, purchases, the user's drive)

Index once, search many times:

```bash
# Build a tab index: path, duration, channels, rate (ffprobe ships with ffmpeg)
find "$LIB" -type f \( -iname '*.wav' -o -iname '*.flac' -o -iname '*.aif*' \) -print0 |
 while IFS= read -r -d '' f; do
   d=$(ffprobe -v error -show_entries format=duration:stream=channels,sample_rate -of csv=p=0 "$f" | tr '\n' ',')
   printf '%s\t%s\n' "$f" "$d"
 done > library.tsv
grep -i 'DOORWood' library.tsv | grep -i slam      # UCS names make this work
```

Most pro bundles (Sonniss, BOOM, PSE) use UCS filenames — the CatID grep is the search. Also read embedded BWF/iXML descriptions: `ffprobe -show_entries format_tags "$f"`.

## Sources: see `research/sources.md` for links and dates.
