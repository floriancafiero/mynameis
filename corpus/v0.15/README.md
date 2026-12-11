# v0.15 — corpus quality only

No stylometry and no promotion into the 260+50 balanced candidates.

## DMX
Manual semantic alignment of three original transcripts, keyed by source ID and SHA-256, with one-based inclusive line offsets. 58 segments: DMX 543 tokens; Damien 656. Per track: T0465 227/178; T0466 189/233; T0467 127/245. Exclude guest vocals, refrain, mixed lines, other roles and ambiguous turns. Audio and writing credits still pending. Three tracks are fewer than the established four-track balanced threshold. Preserve a separate paired dialogue corpus, do not artificially split songs to meet that threshold.

Role evidence:
- https://time.com/5952926/dmx-legacy-hip-hop/ (Dame Grease confirms all voices in Damien; also identifies a separate dual-voice performance in Stop Being Greedy)
- https://www.theringer.com/2021/04/12/music/dmx-earl-simmons-syllabus-belly-damien-how-its-goin-down (trilogy)
- https://music.apple.com/us/song/1440822581 (guest Marilyn Manson)
- https://manson.wiki/The_Omen (secondary account of the two DMX roles; guest chorus)

## Full-sample integrity audit
Original private archives: 1970 records across three JSONL payloads, 996 distinct track/hash pairs, all supplied SHA-256 values recomputed successfully. All 310 selected track/hash pairs resolved to exact source texts; 310 distinct track IDs. No duplicate after removing section headings, NFKC normalization, casefolding, apostrophe normalization and tokenization. For all 47,895 unordered pairs, no pair reached Jaccard >= .50 or containment >= .80 on sets of word 5-grams (same tokenization except NFKC). This is a duplicate screening result, not a proof of transcript accuracy or persona attribution.

## Next targeted recording acquisition
Kendrick Lamar: Alright and For Sale? (Interlude), To Pimp a Butterfly (2015). Lucy is independently attested in the artist interview https://www.theguardian.com/music/2015/jun/21/kendrick-lamar-interview-to-pimp-a-butterfly-trayvon-martin ; For Sale? voice https://www.newyorker.com/culture/cultural-comment/kendrick-lamar-pimp-butterfly ; second verse of Alright and For Sale? https://podscripts.co/podcasts/dissect/s1e10-for-sale-by-kendrick-lamar ; track metadata https://musicbrainz.org/release/b4d6e526-4195-49bc-b660-b6df4c27686e/disc/1 . No new transcript acquired yet.
DMX: Stop Being Greedy, 1998, candidate separate two-voice contrast; do not identify its darker voice as Damien without evidence.
Tyler: Rusty T0374, source 133413, SHA 11bd1ba5cba4ad2e30eb7149331de8dc49780e464ab3eac40e93171007b140ac, line 107 is explicitly headed Sam (spoken outro); verse 3 mixes Earl Sweatshirt and Sam, exclude from clean rap sample until individually separated. Wolf and Cowboy have mixed-role skits; IFHY outro mixes Wolf and Salem. No whole-song promotion.
