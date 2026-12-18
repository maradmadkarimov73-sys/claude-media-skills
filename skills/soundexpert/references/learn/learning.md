> Read when: at Brief (load the taste profile) and after the user reacts to a mix (update it).

# Learning the user's taste

A sound designer who works with someone for a year stops asking "how loud?".
They remember. The taste profile is that memory: short, written in plain
words, backed by evidence, and edited by the user whenever they like.

## Where the profile lives

1. **The host app has agent memory** (AtomCut: `memory_read` /
   `memory_append` / `memory_replace`): keep the profile there, in a section
   named `Sound`. Do not also write a file; two copies will disagree.
2. **Otherwise**, use files, from the template `schemas/profile.template.md`:
   project `./.soundexpert/profile.md` overrides global
   `~/.soundexpert/profile.md`, line by line.
3. Neither exists yet: create it only after the first piece of evidence (see
   Observe). Never create an empty profile.

## Read (at Brief)

- Read it before choosing a style. It breaks ties; it never overrides the
  brief for this piece. ("Usually sparse" does not beat a trailer brief.)
- The user's own edits are the truth. A line they changed or deleted is not
  to be re-added from older evidence.
- Use `Defaults` for platform and loudness when the brief doesn't say.

## Observe (after every review)

Evidence is something the user **did** or **said**, never what you think
they might like:

| Signal | Weight | Example line |
|--------|--------|--------------|
| Deleted or muted a cue | strong reject | "Cuts risers before logo hits" |
| Asked for a change ("less", "drier", "no music") | strong | "Wants UI clicks felt, not heard" |
| Moved or re-levelled a cue | medium | "Pulls impacts 2–3 dB under default" |
| Kept a cue through two reviews | medium keep | "Keeps paper foley on cards" |
| Said nothing | none | (write nothing) |

Before you report, diff what is on the timeline (or the cue sheet) against
what you placed. A user's silent change is the most honest feedback you
will get.

## Append (with evidence)

One observation per line, one line per lesson:

```
- <what they prefer, as a rule you can act on> (seen: <what they did>, <project>, <YYYY-MM-DD>)
```

- Write rules, not events: "Prefers silence before the hero hit", not
  "deleted c7".
- Put the line in the template's section: Defaults, Keeps, Rejects, Sources
  they trust, Signature. In app memory, prefix the line with that name
  (`Rejects: …`) since everything sits under one `Sound` section.
- Saw it again? Don't add a copy. Add the new evidence to the existing line
  instead (`seen: …; …`).
- Contradicted by a later choice? Replace the line. The newest evidence wins,
  and the reason goes in the line.

## Keep it short (≤ 80 lines)

- Past ~60 lines, condense: merge lines that say the same thing, drop rules
  with one piece of evidence older than six months, keep every Signature line.
- In app memory, condense with `memory_replace {section:"Sound", text}`, and
  keep every line that still holds, with its evidence.
- Never store project content (scripts, client names, files). Store taste.

## Promote to a style

When a profile has a coherent Signature (three or more lines that hold across
at least three projects), offer once: "Your choices are consistent enough to
be a style. Save it?" On yes:

1. Copy `schemas/style.template.md` to `references/styles/<handle>.md`
   (or the user's own styles folder) with a stable `id`.
2. Fill it from Defaults, Keeps, Rejects and Signature, turning each line
   into a rule with numbers (density, levels, sync lead, ducking depth).
3. Put the new id in `Defaults → Styles they reach for`.

The profile keeps learning; the style is a snapshot of it that anyone can use.

## Say what you learned

When you append, tell the user in one sentence ("Noted: you cut risers
before logo hits, so I'll leave that silence from now on."). They can then
correct it right away, which is the best evidence there is.
