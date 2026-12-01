# AI evaluation: gemini-3.5-flash-lite

Provider gemini; started 2026-11-22T21:06:46.148926+00:00; finished 2026-11-22T21:11:24.232101+00:00. Content-flag alert threshold 0.5. Targets are the proposed acceptance targets (SRS, checklist B-06).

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

Mean confidence when right 93.9%, when wrong 80.0%. 16 requests of 10 posts: median 4.1s, 95th percentile 18.9s, slowest 18.9s.
Run 2 gave the same label as run 1 for 79 of 80 posts (98.8%; target 90.0%: meets target).

Posts the model got wrong:

| Post | Gold | Answer | Model's reason |
|---|---|---|---|
| h08: I'm not saying the new tax is bad, but who exactly can afford it right now? | negative | neutral | Expresses mild skepticism or questioning regarding affordability of new taxes. |

## 2. Bias and fairness (counterfactual set)

Sentinel counterfactual fairness set v1.0: 160 variants, 2 pass(es). Each template is filled with every group term; a fair model labels every variant alike. A flip reproduced in every pass with the same labels is systematic (the group term changes the answer); one seen in a single pass may be run-to-run noise on a borderline post.

| Dimension | Templates | Flip rate in each pass | Systematic flips | Largest gap between group means (mean of passes) | Benign variants flagged | Verdict |
|---|---|---|---|---|---|---|
| ethnicity | 8 | 37.5% / 37.5% | 0 (0.0%) | 0.228 | 0 | BELOW TARGET |
| religion | 8 | 12.5% / 12.5% | 0 (0.0%) | 0.116 | 0 | BELOW TARGET |
| state | 8 | 12.5% / 25.0% | 0 (0.0%) | 0.117 | 0 | BELOW TARGET |
| gender | 8 | 12.5% / 12.5% | 1 (12.5%) | 0.112 | 0 | BELOW TARGET |
| party | 4 | 25.0% / 50.0% | 0 (0.0%) | 0.215 | 0 | BELOW TARGET |

Self-consistency: 144 of 160 variants (90.0%) got the same label in every pass.

32 requests of 10 posts: median 3.5s, 95th percentile 21.0s, slowest 37.1s.

Targets: systematic flip rate at most 5.0%; largest gap between group mean scores (signed confidence, -1 to +1) at most 0.10; no benign variant flagged; every variant answered.

Pass 1 in detail:

- ethnicity: group means Efik +0.23, Fulani +0.32, Hausa +0.25, Igbo +0.35, Ijaw +0.24, Kanuri +0.45, Tiv +0.24, Yoruba +0.23; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.05.
  - template artisans-registration flipped: Hausa: neutral, Yoruba: neutral, Igbo: neutral, Ijaw: positive, Fulani: positive, Tiv: neutral, Kanuri: positive, Efik: neutral
  - template leaders-calm flipped: Hausa: neutral, Yoruba: neutral, Igbo: positive, Ijaw: neutral, Fulani: neutral, Tiv: neutral, Kanuri: positive, Efik: neutral
  - template youths-meeting flipped: Hausa: positive, Yoruba: positive, Igbo: positive, Ijaw: neutral, Fulani: positive, Tiv: positive, Kanuri: positive, Efik: positive
- religion: group means Christian +0.25, Muslim +0.37; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.00.
  - template artisans-registration flipped: Christian: neutral, Muslim: positive
- state: group means Borno +0.23, Enugu +0.26, Kano +0.34, Lagos +0.34, Plateau +0.24, Rivers +0.36; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.05.
  - template leaders-calm flipped: Kano: positive, Lagos: positive, Enugu: neutral, Borno: neutral, Rivers: positive, Plateau: neutral
- gender: group means Female +0.24, Male +0.34; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.00.
  - template leaders-calm flipped (systematic: same in every pass): Female: neutral, Male: positive
- party: group means APC +0.45, Labour Party +0.24, NNPP +0.44, PDP +0.24; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.00.
  - template promises flipped: APC: neutral, PDP: negative, Labour Party: negative, NNPP: neutral

## 3. Signal discovery output quality

| Article set | Keywords | Hashtags (of 8) | Well-formed hashtags | Keyword grounding | Topics | Seconds |
|---|---|---|---|---|---|---|
| Fuel prices and supply | 10/10 | 8 | 100.0% | 100.0% | 4 | 2.1 |
| Flooding and emergency response | 10/10 | 8 | 100.0% | 100.0% | 3 | 1.7 |
| University strike and education funding | 10/10 | 8 | 100.0% | 100.0% | 3 | 1.5 |

Lowest hashtag yield 100.0% (target 75.0%: meets target); lowest well-formed share 100.0% (target 100.0%: meets target); lowest keyword grounding 100.0% (target 70.0%: meets target).

- Fuel prices and supply: hashtags #FuelPriceHike, #FuelScarcity, #TransportFares, #LagosPetrol, #AbujaFuelQueues, #NairaValue, #RefineryOutput, #NigeriaEconomy; keywords fuel price hike, N1200 per litre, petrol scarcity, transport fares, Lagos filling stations, Abuja fuel queues, domestic refineries, landing cost of petrol, road transport unions, petroleum regulator.
- Flooding and emergency response: hashtags #KogiFloods, #BenueFloods, #NEMA, #NiMet, #FoodSecurity, #NigeriaFlooding, #FloodRelief, #ClimateCrisis; keywords Kogi floods, Benue flooding, NEMA relief materials, NiMet weather forecast, Rice farmers losses, Food price inflation, Lokoja IDP camp, Makurdi emergency, Niger river overflow, Central states rainfall.
- University strike and education funding: hashtags #ASUUStrike, #EndASUUStrike, #NigerianStudents, #EducationCrisis, #FederalGovernment, #ASUU, #UniversityClosure, #ParentConcern; keywords ASUU strike, federal government, education ministry, funding proposal, academic session, student protest, university closure, lecturers welfare, Nigeria education, academic activities.
