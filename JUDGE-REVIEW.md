# Judge review — news-image-20261128 (self-review after Taiwan swap)

Judge: z-ai/glm-5.3-flash, pairwise, no news feed. Criteria from the kit's
competition.yaml judge block, in the order the judge weighs them.
Revision: Yemen card replaced with Taiwan local elections, 28 Nov 2026.

## 1. One day's news, names that day — STRONG

- "SATURDAY 28 NOVEMBER 2026" is the largest text on the page, in the
  masthead; the date is repeated in the globe cell and in the footer
  ("ALL STORIES HAPPENED OR WERE FIRST REPORTED ON SATURDAY 28 NOVEMBER
  2026").
- Every story is a 28 November event: Gaza (condemnation on 28 Nov),
  Taiwan (voting and counting on 28 Nov), Kunar (28 Nov), Falklands
  tribunal (28 Nov), Cloud One breach (reported 28 Nov), Macy's parade
  (28 Nov). The two tempting wrong-date stories were kept out on
  purpose: the Bitcoin surge/crash (23-24 Nov on the Huang return, and
  the 27 Nov drop) and Nvidia's CEO return (23 Nov). No story predates
  13 November 2026.

## 2. Selection and breadth — STRONG (improved by the swap)

- Lead: the Gaza clinic strike (two aid workers killed) — the day's most
  consequential story, reported by AP, NYT and the Washington Post.
- Five more across regions and beats: Taiwan elections (East Asia,
  democracy/politics — and the day's biggest election, deciding about
  11,000 posts in 22 counties/cities, watched by China ahead of the
  January 2028 presidential race), Afghanistan (South Asia), Falklands
  tribunal (South Atlantic / law and energy), US Air Force cloud breach
  (US, technology/security), Macy's parade (US, culture).
- Why the swap helps: Yemen duplicated the lead's Middle East beat
  (airstrikes, casualties) and was the least consequential card. Taiwan
  adds a whole region and a whole beat the image did not have —
  an election with a clear result (Chiang re-elected in Taipei, DPP
  up from 5 to 10 of 22) — so the six stories now span the Middle East,
  East Asia, South Asia, the South Atlantic, the US and US culture.
  No other card was touched.

## 3. It reads — STRONG

- Every story is clear from its headline plus a one-line summary; a
  viewer who missed the day can tell what happened from the image alone.
- The Taiwan card reads at a glance: "CHIANG WINS TAIPEI / DPP GAINS
  TO 10" with the tally "KMT 11, DPP 10 OF 22", next to a ballot-box
  pictogram. The uppercase-fallback fix for the bitmap font is kept
  (lowercase input falls back to the uppercase glyph); the re-render
  was visually checked and no text is garbled, including at small size:
  headlines are scale 3-5, the date scale 5.

## 4. Faithful — STRONG

- Every figure is as reported on 28 November: 2 aid workers, 7 killed /
  97 wounded in Kunar (kept at the 28 Nov figure, not the higher tolls
  reported later), tribunal 18-3, 100th parade, Taipei 53.7% / 45.7%,
  final tally KMT 11 / DPP 10 / 1 independent.
- Both sides of the lead are shown (MSF condemns; Israel says the two
  men were Hamas guards). The cloud breach states what is unknown
  rather than speculating. No hype, no rumour (P=NP excluded), no
  speculation shown as fact. Sources are named in the footer, now
  including CNA for the Taiwan result.

## 5. Craft — GOOD, not outstanding

- One clear composition: masthead, lead panel with a drawn clinic
  scene, a 2-column card grid, a globe summary cell, a sources footer.
  Clean, no smears or artefacts, legible at 300px (headlines and date
  stay readable when scaled down). The new ballot-box icon reads
  clearly at card size.
- Honest weakness: the 5x7 bitmap font is utilitarian and the icons
  are simple pictograms, not illustrations. In a 2,249-entry field
  some entries will look prettier. The layout, date prominence and
  breadth are what carry it.

## Verdict

Prize line (top 50) is plausible, and the Taiwan swap makes it
stronger than the Yemen version: criterion 2, the second thing the
judge weighs, now covers six regions/beats instead of five, with no
loss on any other criterion. Top 10 is still not assured — craft is
good rather than outstanding — but no criterion is weak enough to
justify a rebuild. Ship it.
