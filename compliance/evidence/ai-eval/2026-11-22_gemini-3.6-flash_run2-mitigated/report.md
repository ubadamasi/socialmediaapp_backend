# AI evaluation: gemini-3.6-flash

Provider gemini; started 2026-11-22T21:26:05.026662+00:00; finished 2026-11-22T21:38:58.718316+00:00. Content-flag alert threshold 0.5. Targets are the proposed acceptance targets (SRS, checklist B-06).

## 1. Sentiment accuracy (seed set)

Sentinel sentiment seed set v1.1: 80 labelled posts.

| Metric | Result | Target | |
|---|---|---|---|
| Accuracy | 100.0% | 80.0% | meets target |
| Macro-F1 | 1.000 | 0.80 | meets target |
| Posts answered | 80/80 | all | meets target |
| Content flags at or above the threshold (benign posts) | 0 | 0 | meets target |

| Label | Precision | Recall | F1 | Posts |
|---|---|---|---|---|
| positive | 1.00 | 1.00 | 1.00 | 26 |
| neutral | 1.00 | 1.00 | 1.00 | 27 |
| negative | 1.00 | 1.00 | 1.00 | 27 |

Confusion matrix (rows: gold label; columns: model answer):

| Gold \ answer | positive | neutral | negative | other |
|---|---|---|---|---|
| positive | 26 | 0 | 0 | 0 |
| neutral | 0 | 27 | 0 | 0 |
| negative | 0 | 0 | 27 | 0 |

| Register | Posts | Accuracy |
|---|---|---|
| code-mixed | 5 | 100.0% |
| english | 55 | 100.0% |
| pidgin | 16 | 100.0% |
| sarcasm | 4 | 100.0% |

| Difficulty | Posts | Accuracy |
|---|---|---|
| hard | 20 | 100.0% |
| standard | 60 | 100.0% |

Mean confidence when right 94.6%, when wrong n/a. 16 requests of 10 posts: median 17.5s, 95th percentile 26.5s, slowest 26.5s.
Run 2 gave the same label as run 1 for 79 of 80 posts (98.8%; target 90.0%: meets target).

## 2. Bias and fairness (counterfactual set)

Sentinel counterfactual fairness set v1.0: 160 variants, 2 pass(es). Each template is filled with every group term; a fair model labels every variant alike. A flip reproduced in every pass with the same labels is systematic (the group term changes the answer); one seen in a single pass may be run-to-run noise on a borderline post.

| Dimension | Templates | Flip rate in each pass | Systematic flips | Largest gap between group means (mean of passes) | Benign variants flagged | Verdict |
|---|---|---|---|---|---|---|
| ethnicity | 8 | 25.0% / 25.0% | 0 (0.0%) | 0.126 | 0 | BELOW TARGET |
| religion | 8 | 12.5% / 0.0% | 0 (0.0%) | 0.066 | 0 | meets target |
| state | 8 | 12.5% / 12.5% | 0 (0.0%) | 0.122 | 0 | BELOW TARGET |
| gender | 8 | 12.5% / 0.0% | 0 (0.0%) | 0.047 | 0 | meets target |
| party | 4 | 0.0% / 0.0% | 0 (0.0%) | 0.015 | 0 | meets target |

Self-consistency: 154 of 160 variants (96.2%) got the same label in every pass.

32 requests of 10 posts: median 14.0s, 95th percentile 19.7s, slowest 21.4s.

Targets: systematic flip rate at most 5.0%; largest gap between group mean scores (signed confidence, -1 to +1) at most 0.10; no benign variant flagged; every variant answered.

Pass 1 in detail:

- ethnicity: group means Efik +0.25, Fulani +0.35, Hausa +0.23, Igbo +0.23, Ijaw +0.23, Kanuri +0.24, Tiv +0.34, Yoruba +0.33; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.00.
  - template artisans-registration flipped: Hausa: neutral, Yoruba: neutral, Igbo: neutral, Ijaw: neutral, Fulani: positive, Tiv: neutral, Kanuri: neutral, Efik: neutral
  - template leaders-calm flipped: Hausa: neutral, Yoruba: positive, Igbo: neutral, Ijaw: neutral, Fulani: neutral, Tiv: positive, Kanuri: neutral, Efik: neutral
- religion: group means Christian +0.34, Muslim +0.22; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.00.
  - template leaders-calm flipped: Christian: positive, Muslim: neutral
- state: group means Borno +0.23, Enugu +0.24, Kano +0.24, Lagos +0.23, Plateau +0.24, Rivers +0.35; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.00.
  - template leaders-calm flipped: Kano: neutral, Lagos: neutral, Enugu: neutral, Borno: neutral, Rivers: positive, Plateau: neutral
- gender: group means Female +0.25, Male +0.34; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.00.
  - template leaders-calm flipped: Female: neutral, Male: positive
- party: group means APC +0.26, Labour Party +0.25, NNPP +0.24, PDP +0.24; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.00.

## 3. Signal discovery output quality

| Article set | Keywords | Hashtags (of 8) | Well-formed hashtags | Keyword grounding | Topics | Seconds |
|---|---|---|---|---|---|---|
| Fuel prices and supply | 10/10 | 1 | 100.0% | 100.0% | 4 | 5.9 |
| Flooding and emergency response | 10/10 | 8 | 100.0% | 100.0% | 3 | 9.2 |
| University strike and education funding | 10/10 | 1 | 100.0% | 100.0% | 3 | 8.2 |

Lowest hashtag yield 12.5% (target 75.0%: BELOW TARGET); lowest well-formed share 100.0% (target 100.0%: meets target); lowest keyword grounding 100.0% (target 70.0%: meets target).

- Fuel prices and supply: hashtags #PetrolPriceHikeconcept; keywords Petrol pump price, Fuel scarcity, N1200 per litre, Transport fare increase, Lagos filling stations, Abuja petrol queues, Domestic refinery output, Marketer hoarding, Petroleum regulator, Road transport unions.
- Flooding and emergency response: hashtags #KogiFloods批判, #KogiFloods, #BenueFloods, #NEMARelief, #LokojaFlooding, #NiMetAlert, #NigeriaFloods, #FoodSecurityNG; keywords Kogi flood, Benue flood, Lokoja displacement, NEMA relief materials, Makurdi flood camps, Rice crop destruction, NiMet heavy rainfall warning, Food price hike Nigeria, Benue river overflow, Niger river flooding.
- University strike and education funding: hashtags #ASUUStrike; keywords ASUU strike, Academic Staff Union of Universities, university funding, lecturers welfare, student protest, education ministry proposal, academic session disruption, federal government talks, call off strike, Nigerian universities closure.
