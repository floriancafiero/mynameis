# Visual persona differentiation — v0.1 (2026-12-11)

## Scope and unit
One recurring artistic persona within an artist, contrasted with one or more other documented personas of the same performer. These are candidate-level documentary annotations, not segment labels. Keep the nominal, visual, narrative, vocal/acoustic and textual dimensions separate. This table cannot be used to assign lyrics to speakers or to select cases by stylometric separation. The initial convenience pilot deliberately includes both strong visual cases and unresolved cases; it cannot estimate prevalence.

## Visual coding
- 2: recurring, persona-specific visual marker(s), documented across at least two distinct occasions or media, or explicitly described as a recurring convention by a credible first-person or scholarly source, with corroboration. A project campaign can count, but mark campaign scope.
- 1: a credible persona-specific visual contrast in a single context, or inconsistent visual marker(s). Do not count simple shifts of fashion or age unless tied explicitly to the persona.
- 0: sufficiently documented explicit absence of systematic visual differentiation relative to the named comparator, after checking relevant materials. Silence in a source is not evidence of absence.
- NA: evidence insufficient, conflicting, or no usable comparator. Do not treat as 0.

A marker can be a mask, costume, makeup, hairstyle, or recurring drawn/animated representation. Code whether it is embodied (performer), represented (artwork/character), or mixed. A project cover alone does not establish a persona-specific image. Record the period and scope; a retrospective reconstruction is not evidence of contemporaneous recurrence. A named album is not necessarily a distinct speaker. Acoustic transformations (pitch, accents) do not count as visual markers.

## Evidence and validation
Each evidence row is a paraphrase of an accessible source or its indexed description, not a claim that the original video/image was inspected. Record source URL, publication year if known, time scope, mode of evidence, and limitation. Multiple articles covering the same event count as one occasion. For each candidate, seek 3–5 useful documents if available, ideally direct artist testimony and contemporaneous official artifacts. Record the actual artifact identifier or timestamp during second-pass review. Do not store copyrighted images or lyrics in Git. For uncertain or missing cases, keep NA and list next steps. Separate visual profiles (directional; who owns the marker) from eventual symmetric pairwise contrast; do not score a comparator 0 merely because its counterpart has a strong marker.

Scores are provisional single-review judgments and require independent second coding, adjudication, and matching to the corpus's stable artist/persona identifiers before merging. Reviewers must be blind to stylometric scores. Do not collapse nominal and visual dimensions or convert stylistic distances into arbitrary ordinal bins for statistical analysis. Record time and context when linking visual profiles to lyrical recordings. Treat project-only campaigns and disputed labels as sensitivity strata.

## Files
- visual_evidence.csv: source-level observations, with local evidence IDs.
- visual_profiles.csv: one row per candidate and comparator; scores and evidence links.
- No direct image/video inspection, duplicate source audit beyond obvious shared events, second reviewer or stylometric analysis in this initial pass.
