# THE WORLD IN ONE FRAME
[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/zairzuab/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/zairzuab/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

An original illustrated editorial atlas for [Sum up 3 December's world news in one image](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203).

Thursday, December 3, 2026 is named in the artwork. A central orthographic Earth connects three dominant subjects—damage to diplomatic infrastructure in Kyiv, Kim Jong Un's completed China visit, and the climate outlook—with nine smaller illustrated reports. Midnight blue, warm ivory, restrained gold/red/blue accents, and an original monoline vector alphabet establish a single visual language. This is editorial illustration, not a documentary photograph or an exact rendering of particular buildings.

## Reproduce

Python 3.13 or newer, standard library only. Nothing is installed. No network, API, downloaded font, external asset, or pre-rendered image is used at execution time.

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

For a container-style destination:

    MAKEFUN_OUTPUT_DIR=/output python3 main.py

The default destination when MAKEFUN_OUTPUT_DIR is unset is ./out/entry.png. The program creates its output directory, then writes a deterministic 1024 × 1024 RGBA PNG below 1 MiB. The actual entry is main.py; generated PNG previews must NOT be committed as input assets.

Three generator directions are retained for reproducibility:

    MAKEFUN_OUTPUT_DIR=out-a python3 main.py --direction A
    MAKEFUN_OUTPUT_DIR=out-b python3 main.py --direction B
    MAKEFUN_OUTPUT_DIR=out-c python3 main.py --direction C

A is the selected, refined central-atlas layout; B is the newspaper layout; C is the timeline-led layout. All use the same factual ledger. A has the most explicit qualifications on older reports and is the intended entry. B/C are development comparisons, not additional submissions.

## Reports represented

1. Ukraine / Germany: Germany summons Russia's envoy on December 3 after December 2 damage to its Kyiv embassy.
2. China / DPRK: Kim heads home after Xi talks; state visit concludes, reported December 3.
3. Global climate: November preliminary ERA5-based analysis, originally December 2, shows approximately +2.05°C versus 1850–1900; separately WMO issues a December 3 forecast that El Niño will persist. The image explicitly dates the analysis; this is not a claim that a single month equals the long-term Paris threshold.
4. India: December 3 passage of delimitation-linked women's reservation legislation; 33% seats and a 2029 plan.
5. Gaza: authorities report Thursday that a child drowned as floods worsen.
6. Sudan: UN reports Thursday that an aid guesthouse in Nyala was apparently hit by a drone the previous evening.
7. Brazil: October factory output falls 0.2% month-on-month in data released December 3.
8. Markets / technology: Bitcoin slides amid encryption-security concerns, not a claim that its encryption was broken.
9. China economy: November services grow while hiring falls, survey coverage December 3.
10. Eurozone: final November services PMI 51.4, released December 3.
11. Haiti: hospital care returns at a new annex; December 2 opening, explicitly labelled as a December 3 report.
12. Space: Europa Clipper's Earth gravity assist planned for 20:14 UTC on December 3, not represented as completed at the research cut-off.

NEWS_RESEARCH.md maps every story to dated source URLs, attribution, reference periods, confidence, and limitations. The bottom timeline mixes report publication times, survey-release time, and one clearly marked planned encounter; it is not a claim that all underlying events happened at those hours. Casualty totals, unsupported quotes, and unverified launch/arrival claims are deliberately omitted.

## Engineering and verification

main.py contains an original scanline polygon rasterizer, stroked paths, circles, layered flat fills and ocean gradients, 2× supersampling, an embedded coordinate-path alphabet, and a hand-written PNG container using struct and zlib. All scene geometry and glyph coordinates are authored in source. No base64 image or compressed pre-built raster is embedded.

Verified under Python 3.13.18 with isolated mode and site packages disabled (-I -S): two executions produce identical 78,066-byte PNGs. Both SHA-256 hashes:

    d10412d2b1d1cfa5819c8a88dfd607861cfc38eae850a1441c030fb1463a3940

Independent PNG parsing checked signature, 1024 × 1024 IHDR, RGBA8, all chunk CRCs, complete zlib stream, scanline size, opacity, IEND, and no trailing bytes. All final-layout text bounds and secondary-label vertical spacing pass automated geometry checks. The normal local reproduction command was also run twice with matching hashes.

Limits: automated geometry does not certify visual quality. Full-resolution/thumbnail visual inspection was blocked by the local vision service's HTTP 403 and absence of a desktop display. No competition judge score is claimed: the kit withholds its scorer, so grade-local cannot judge this entry. Haiti's first worldwide reporting date is not proven; its older event date is visible. These editorial and visual-review limitations should be resolved by the parent before submission.

## License

MIT, preserving the kit starter's LICENSE. The original embedded glyph-coordinate data additionally carries a CC0 dedication in main.py. No third-party artwork, font file, or competitor code is included.
