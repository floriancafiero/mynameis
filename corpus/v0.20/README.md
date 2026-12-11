# v0.20 — candidate corpus correction, no stylometry

Reconstruct all 637 original selected segment boundaries using exact source hashes. 214 named preceding headers, no internal section headings, 271 segments with bracket/parenthesis markup requiring review, not necessarily guest speech.

T0753 Halfsharkalligatorhalfman: three segments (316 words) belong to Mr. Gerbik, not Dr. Octagon, as named headers and independent sources indicate: https://www.spinmagazine.com/2024/07/kool-keith/ and https://www.villagevoice.com/top-10-greatest-kool-keith-aliases/ . Remove T0753 from main, retain as exploratory. Substitute T0737 Earth People, already archived (source 63962), 3 named Dr. Octagon verses, 312 words. Its 1995 date was previously flagged because the album is from 1996; original single confirmed by https://www.allmusic.com/artist/keith-mn0000777156 and https://first-avenue.com/performer/kool-keith/ . Original and remix are separate manifest entries; neither was selected previously. No exact or threshold-level 5-gram duplicate with other selected recordings. Corrected candidate inventory remains 260 main + 50 auxiliary. Source audio and writing credit still require validation. Historical v0.12 untouched; apply persona_corrections.csv as an overlay. Mr. Gerbik is outside the 50 balanced auxiliary recordings. The v0.19 additions remain separate candidates.

## Variant audit
For eight selected recordings with alternative texts, compare selected segments with approximate best local token windows in each alternative (not exhaustive). Minimum of best segment-level scores per recording:
- T0429 I Declare War: 1.0
- T0432 Enemies All Around Me: 1.0
- T0436 Murder Spree: 1.0
- T0431 The Center of Attraction: .99346
- T0434 Rise of the Ghostface Killah: .97826
- T0435 Revenge Is Sweet: .91018
- T0788 Same Song: .87879
- T0790 Nuttin’ Nis Funky: .26667

Five pass >=.95 on every selected segment against at least one variant; three remain below threshold. Best variant may differ by segment; agreement is not independent validation or proof of audio fidelity. Retain all original source variants, no automatic transcript replacement.

The separate researcher v0.20 ZIP contains full corrected candidate inventory, segment manifest, audit tables and reproduction script. No new download. No stylometry.
