# CONTEXT — news-image-20261203 entry

Build a deterministic Python program (main.py, Python 3.13, standard library only:
os, struct, zlib — nothing else) that renders one 1024x1024 PNG newspaper front
page to $OUT_DIR/entry.png (OUT_DIR env var overrides; default /output). Two runs
must produce byte-identical output: no randomness, no clock, no network, no file
input. Keep the PNG under 1 MiB.

## Judging criteria (verbatim, most important first)
1. It is one day's news and names that day: specific events of that day,
   recognisable in the image, and the date it sums up. An image that names no
   day, shows no news, is about a day before 13 November 2026, or shows as its
   day's news events you know happened before that date, loses to any that does not.
2. Selection and breadth: the day's most consequential stories, across regions
   and fields, not one country's or one beat's.
3. It reads: a viewer who missed the day can tell what happened from the image
   alone, each story clear from its picture and any short labels, with nothing
   self-contradictory, implausible or that you know to be false.
4. Faithful: what happened, as reported, without hype, or speculation shown as fact.
5. Craft: one clear composition, drawn or rendered cleanly, legible at about 300
   pixels across, with no smears, artefacts or garbled text.

Hard rules: the date "3 December 2026" must appear prominently (masthead) and NO
other date may appear anywhere in the image. No earlier dates, no year-2025
dates, no "Nov", no timestamps. Use short ALL-CAPS labels. Facts must be exactly
as reported below — do not exaggerate, do not invent numbers.

## The day's news (3 December 2026, plus first-reported 2 Dec items)
1. WARREN BUFFETT DIES AT 96 — the "Oracle of Omaha", Berkshire Hathaway's
   legendary investor, died; worldwide obituary coverage (WSJ top story 3 Dec).
2. FORT HOOD FIRING SQUAD — Nidal Malik Hasan, the Fort Hood shooter who killed
   13 people, executed by firing squad at Fort Hood, Texas, on 3 December; first
   US military firing-squad execution since World War Two (BBC).
3. RUSSIA HITS UKRAINE — overnight strikes killed five and damaged a major
   bridge; about 40 missiles and nearly 100 drones fired in a morning barrage (WSJ).
4. NORTH KOREA-CHINA SUMMIT — Kim Jong-un's first state visit to China concluded
   after two days of summit talks with Beijing (3 Dec).
5. CALIFORNIA MONSTER STORM — torrential rain flooded Southern California;
   drivers stranded, one person swept away, ~23 cm rain in 24 h in Ventura
   County; flood warnings for millions (AP, 2 Dec).
6. IRAN-GULF TENSIONS — Iran now attacking the tugboat fleet keeping the Strait
   of Hormuz open, widening targets beyond tankers; Trump said the US no longer
   seeks a deal with Iran and new strikes are unlikely (WSJ/CBS).
7. UN: ISRAEL WAR CRIMES IN LEBANON — UN investigation found Israel committed
   war crimes (murder, forcible transfer) in Lebanon; also accused Hezbollah of
   indiscriminate attacks; Houthis killed dozens of Yemeni soldiers (CNN/CBS).
8. INDIA PARLIAMENT BILL — Lok Sabha passed a bill to expand the lower house
   from 543 to as many as 850 seats and reserve 33% for women (2 Dec).
9. US-MEXICO TRADE DEAL — top trade officials closing in on an interim trade
   deal, aiming to finalize before the G20 summit later this month (Politico).
10. MAURITANIA MIGRANT BOAT — a boat carrying migrants from Senegal to Europe
    capsized off Mauritania, killing at least 100 (Reuters, 1 Dec).
11. MALAYSIA DRUG BUST — 22 arrested incl. 9 air force personnel over syndicate
    that smuggled narcotics on military planes, value ~US$37.5 million (2 Dec).
12. MICHAEL CAINE DIES AGED 93 — the two-time Oscar-winning British actor died.

Market snapshot (safe to show as ticker numbers): DJIA 51257, S&P 500 7401,
Gold 3686, Crude Oil 87, BTC 59185.

## Layout (use all of the above)
- Masthead band: "WORLD NEWS" + highlighted band "3 DECEMBER 2026" (bold,
  prominent — the only date on the page).
- 2x4 grid of news cards (8 cards): each with region tag + colour, headline
  (1-2 short lines), a flat pictogram icon, a 1-2 line ALL-CAPS label, and a
  small sub-line with one factual detail. Choose the 8 strongest, most
  cross-regional/cross-field stories (cover: US, Asia x2, Europe, Middle East
  x2, Latin America/trade or Africa, business/obituary).
- Bottom ticker band: 2-3 lines of additional headline keywords + market
  snapshot numbers (real digits, clearly rendered glyphs — no O/0 confusion).

## Defect checklist (sweep every line before finishing)
- No date anywhere except "3 December 2026" in the masthead band.
- No text clipped at card or image edges; every headline word fully rendered.
- Real digit glyphs; no floating noise pixels; no large blank areas in cards.
- Every line of text fits its measured width; text legible at 300px (min font
  scale 2 for body, larger for headlines/masthead).
- File < 1 MiB; exactly 1024x1024; valid whole PNG; deterministic (same sha256
  on two runs).

Also write LICENSE (plain canonical MIT text, SPDX line NOT at the very end) and
README.md titled "Front page of 3 December 2026" with the three make.fun badge
links for slug news-image-20261203 and owner/repo alexbot233/news-image-20261203
(same format as a make.fun news-image entry README).
