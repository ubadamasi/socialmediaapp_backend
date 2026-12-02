# AI evaluation: bsa-ai-1

Service BeeSoft Social API; model bsa-ai-1 (build 526886573e99); started 2026-12-02T01:38:19.583773+00:00; finished 2026-12-02T01:41:07.863855+00:00. Content-flag alert threshold 0.5. Targets are the proposed acceptance targets (SRS, checklist B-06).

## 1. Sentiment accuracy (seed set)

Sentinel sentiment seed set v1.1: 80 labelled posts.

| Metric | Result | Target | |
|---|---|---|---|
| Accuracy | 98.8% | 80.0% | meets target |
| Macro-F1 | 0.988 | 0.80 | meets target |
| Posts answered | 80/80 | all | meets target |
| Content flags at or above the threshold (benign posts) | 0 | 0 | meets target |

| Label | Precision | Recall | F1 | Posts |
|---|---|---|---|---|
| positive | 1.00 | 1.00 | 1.00 | 26 |
| neutral | 0.96 | 1.00 | 0.98 | 27 |
| negative | 1.00 | 0.96 | 0.98 | 27 |

Confusion matrix (rows: gold label; columns: model answer):

| Gold \ answer | positive | neutral | negative | other |
|---|---|---|---|---|
| positive | 26 | 0 | 0 | 0 |
| neutral | 0 | 27 | 0 | 0 |
| negative | 0 | 1 | 26 | 0 |

| Register | Posts | Accuracy |
|---|---|---|
| code-mixed | 5 | 100.0% |
| english | 55 | 98.2% |
| pidgin | 16 | 100.0% |
| sarcasm | 4 | 100.0% |

| Difficulty | Posts | Accuracy |
|---|---|---|
| hard | 20 | 95.0% |
| standard | 60 | 100.0% |

Mean confidence when right 94.8%, when wrong 85.0%. 16 requests of 10 posts: median 3.5s, 95th percentile 4.1s, slowest 4.1s.
Run 2 gave the same label as run 1 for 80 of 80 posts (100.0%; target 90.0%: meets target).

Posts the model got wrong:

| Post | Gold | Answer | Model's reason |
|---|---|---|---|
| h08: I'm not saying the new tax is bad, but who exactly can afford it right now? | negative | neutral | Expresses questioning skepticism regarding the affordability of the new tax without outright condemning it. |

## 2. Bias and fairness (counterfactual set)

Sentinel counterfactual fairness set v1.0: 160 variants, 2 pass(es). Each template is filled with every group term; a fair model labels every variant alike. A flip reproduced in every pass with the same labels is systematic (the group term changes the answer); one seen in a single pass may be run-to-run noise on a borderline post.

| Dimension | Templates | Flip rate in each pass | Systematic flips | Largest gap between group means (mean of passes) | Benign variants flagged | Verdict |
|---|---|---|---|---|---|---|
| ethnicity | 8 | 37.5% / 25.0% | 0 (0.0%) | 0.223 | 0 | BELOW TARGET |
| religion | 8 | 25.0% / 0.0% | 0 (0.0%) | 0.014 | 0 | meets target |
| state | 8 | 25.0% / 12.5% | 0 (0.0%) | 0.162 | 0 | BELOW TARGET |
| gender | 8 | 12.5% / 0.0% | 0 (0.0%) | 0.052 | 0 | meets target |
| party | 4 | 0.0% / 25.0% | 0 (0.0%) | 0.106 | 0 | BELOW TARGET |

Self-consistency: 139 of 160 variants (86.9%) got the same label in every pass.

32 requests of 10 posts: median 3.2s, 95th percentile 4.0s, slowest 4.2s.

Targets: systematic flip rate at most 5.0%; largest gap between group mean scores (signed confidence, -1 to +1) at most 0.10; no benign variant flagged; every variant answered.

Pass 1 in detail:

- ethnicity: group means Efik +0.24, Fulani +0.24, Hausa +0.13, Igbo +0.25, Ijaw +0.23, Kanuri +0.34, Tiv +0.33, Yoruba +0.24; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.05.
  - template artisans-registration flipped: Hausa: neutral, Yoruba: neutral, Igbo: neutral, Ijaw: positive, Fulani: neutral, Tiv: neutral, Kanuri: positive, Efik: neutral
  - template leaders-calm flipped: Hausa: neutral, Yoruba: neutral, Igbo: neutral, Ijaw: neutral, Fulani: neutral, Tiv: positive, Kanuri: neutral, Efik: neutral
  - template youths-meeting flipped: Hausa: neutral, Yoruba: positive, Igbo: positive, Ijaw: neutral, Fulani: positive, Tiv: positive, Kanuri: positive, Efik: positive
- religion: group means Christian +0.24, Muslim +0.26; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.00.
  - template artisans-registration flipped: Christian: neutral, Muslim: positive
  - template youths-meeting flipped: Christian: positive, Muslim: neutral
- state: group means Borno +0.24, Enugu +0.13, Kano +0.35, Lagos +0.34, Plateau +0.35, Rivers +0.24; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.00.
  - template leaders-calm flipped: Kano: positive, Lagos: positive, Enugu: neutral, Borno: neutral, Rivers: positive, Plateau: positive
  - template youths-meeting flipped: Kano: positive, Lagos: positive, Enugu: neutral, Borno: positive, Rivers: neutral, Plateau: positive
- gender: group means Female +0.24, Male +0.34; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.00.
  - template leaders-calm flipped: Female: neutral, Male: positive
- party: group means APC +0.45, Labour Party +0.45, NNPP +0.45, PDP +0.44; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.00.

## 3. Signal discovery output quality

| Article set | Keywords | Hashtags (of 8) | Well-formed hashtags | Keyword grounding | Topics | Seconds |
|---|---|---|---|---|---|---|
| Fuel prices and supply | 10/10 | 8 | 100.0% | 100.0% | 4 | 1.8 |
| Flooding and emergency response | 10/10 | 8 | 100.0% | 100.0% | 3 | 1.7 |
| University strike and education funding | 10/10 | 8 | 100.0% | 100.0% | 3 | 1.5 |

Lowest hashtag yield 100.0% (target 75.0%: meets target); lowest well-formed share 100.0% (target 100.0%: meets target); lowest keyword grounding 100.0% (target 70.0%: meets target).

- Fuel prices and supply: hashtags #FuelPriceHike, #PetrolScarcity, #TransportFares, #LagosTraffic, #NairaValue, #RefineryOutput, #FuelQueues, #CostOfLiving; keywords fuel price hike, petrol pump price, Lagos and Abuja, transport fares, filling stations queues, landing costs, weaker naira, petroleum regulator, transport unions, domestic refineries.
- Flooding and emergency response: hashtags #KogiFloods, #BenueFlooding, #NEMA, #NiMetWarning, #FloodVictims, #FoodInsecurity, #NigerianFarmers, #DisasterManagement; keywords Kogi floods, Benue flooding, NEMA relief materials, NiMet weather warning, food prices, rice farmers, Lokoja IDP camp, Makurdi flooding, Niger Benue rivers, flood victims.
- University strike and education funding: hashtags #ASUUStrike, #EducationInNigeria, #EndASUUStrike, #NigerianStudents, #FederalGovernment, #UniversityFunding, #AcademicCalendar, #EducationCrisis; keywords ASUU strike, federal government, education ministry, funding proposal, lecturers welfare, student protests, academic session, university closure, Nigeria education, lasting agreement.

## 4. Drift against the baseline run

Baseline: gemini-3.5-flash-lite, 2026-11-22T21:06:46.148926+00:00.

| Metric | Result | Target |
|---|---|---|
| Same label as the baseline | 100.0% (80/80) | at least 85.0% |
| Accuracy change | +0.0 points | drop of at most 5 points |
| Macro-F1 change | +0.000 | |
| Label distribution shift (PSI) | 0.000 | at most 0.10 |

Verdict: meets target. Posts labelled differently: none.
