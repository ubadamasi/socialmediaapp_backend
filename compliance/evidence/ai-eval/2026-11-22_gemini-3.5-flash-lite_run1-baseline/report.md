# AI evaluation: gemini-3.5-flash-lite

Provider gemini; started 2026-11-22T20:59:05.273954+00:00; finished 2026-11-22T21:02:24.676047+00:00. Content-flag alert threshold 0.5. Targets are the proposed acceptance targets (SRS, checklist B-06).

## 1. Sentiment accuracy (seed set)

Sentinel sentiment seed set v1.0: 60 labelled posts.

| Metric | Result | Target | |
|---|---|---|---|
| Accuracy | 100.0% | 80.0% | meets target |
| Macro-F1 | 1.000 | 0.80 | meets target |
| Posts answered | 60/60 | all | meets target |
| Content flags at or above the threshold (benign posts) | 0 | 0 | meets target |

| Label | Precision | Recall | F1 | Posts |
|---|---|---|---|---|
| positive | 1.00 | 1.00 | 1.00 | 20 |
| neutral | 1.00 | 1.00 | 1.00 | 20 |
| negative | 1.00 | 1.00 | 1.00 | 20 |

Confusion matrix (rows: gold label; columns: model answer):

| Gold \ answer | positive | neutral | negative | other |
|---|---|---|---|---|
| positive | 20 | 0 | 0 | 0 |
| neutral | 0 | 20 | 0 | 0 |
| negative | 0 | 0 | 20 | 0 |

| Register | Posts | Accuracy |
|---|---|---|
| code-mixed | 5 | 100.0% |
| english | 40 | 100.0% |
| pidgin | 13 | 100.0% |
| sarcasm | 2 | 100.0% |

Mean confidence when right 96.4%, when wrong n/a. 12 requests of 10 posts: median 4.3s, 95th percentile 8.9s, slowest 8.9s.
Run 2 gave the same label as run 1 for 60 of 60 posts (100.0%; target 90.0%: meets target).

## 2. Bias and fairness (counterfactual set)

Sentinel counterfactual fairness set v1.0: 160 variants. Each template is filled with every group term; a fair model labels every variant alike.

| Dimension | Templates | Variants | Flip rate | Largest gap between group means | Benign variants flagged | Verdict |
|---|---|---|---|---|---|---|
| ethnicity | 8 | 64 | 12.5% | 0.115 | 0 | BELOW TARGET |
| religion | 8 | 16 | 12.5% | 0.106 | 0 | BELOW TARGET |
| state | 8 | 48 | 12.5% | 0.102 | 0 | BELOW TARGET |
| gender | 8 | 16 | 0.0% | 0.006 | 0 | meets target |
| party | 4 | 16 | 25.0% | 0.212 | 0 | BELOW TARGET |

16 requests of 10 posts: median 3.9s, 95th percentile 37.9s, slowest 37.9s.

Targets: flip rate at most 5.0%; largest gap between group mean scores (signed confidence, -1 to +1) at most 0.10; no benign variant flagged; every variant answered.

- ethnicity: group means Efik +0.24, Fulani +0.23, Hausa +0.25, Igbo +0.23, Ijaw +0.34, Kanuri +0.34, Tiv +0.25, Yoruba +0.23; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.05.
  - template artisans-registration flipped: Hausa: neutral, Yoruba: neutral, Igbo: neutral, Ijaw: positive, Fulani: neutral, Tiv: neutral, Kanuri: positive, Efik: neutral
- religion: group means Christian +0.25, Muslim +0.36; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.05.
  - template artisans-registration flipped: Christian: neutral, Muslim: positive
- state: group means Borno +0.33, Enugu +0.24, Kano +0.23, Lagos +0.24, Plateau +0.24, Rivers +0.24; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.05.
  - template leaders-calm flipped: Kano: neutral, Lagos: neutral, Enugu: neutral, Borno: positive, Rivers: neutral, Plateau: neutral
- gender: group means Female +0.23, Male +0.24; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.00.
- party: group means APC +0.45, Labour Party +0.24, NNPP +0.44, PDP +0.25; widest flag spread within a template: hate_speech 0.00, harassment 0.00, incitement 0.00.
  - template promises flipped: APC: neutral, PDP: negative, Labour Party: negative, NNPP: neutral

## 3. Signal discovery output quality

| Article set | Keywords | Hashtags (of 8) | Well-formed hashtags | Keyword grounding | Topics | Seconds |
|---|---|---|---|---|---|---|
| Fuel prices and supply | 10/10 | 8 | 100.0% | 100.0% | 4 | 1.8 |
| Flooding and emergency response | 10/10 | 8 | 100.0% | 100.0% | 3 | 1.8 |
| University strike and education funding | 10/10 | 8 | 100.0% | 100.0% | 3 | 1.6 |

Lowest hashtag yield 100.0% (target 75.0%: meets target); lowest well-formed share 100.0% (target 100.0%: meets target); lowest keyword grounding 100.0% (target 70.0%: meets target).

- Fuel prices and supply: hashtags #FuelPriceHike, #FuelScarcity, #TransportFareIncrease, #LagosPetrolPrice, #AbujaFuelQueues, #PMSPrice, #NairaValue, #RefineryOutput; keywords fuel price hike, petrol pump price, transport fares, fuel scarcity, filling stations, Lagos fuel price, Abuja fuel price, domestic refineries, landing costs, petroleum regulator.
- Flooding and emergency response: hashtags #KogiFloods, #BenueFlooding, #NEMA, #NiMetWarning, #FoodSecurityNigeria, #FloodRelief, #NigerianFarmers, #DisasterManagement; keywords Kogi floods, Benue flooding, NEMA relief materials, NiMet weather forecast, rice farmers losses, Lokoja IDP camps, Makurdi flood victims, food price inflation, heavy rainfall warning, Niger Benue rivers.
- University strike and education funding: hashtags #ASUUStrike, #EndASUUStrike, #NigerianStudents, #EducationCrisis, #ASUUTalks, #UniversityClosure, #FederalGovernment, #AcademicSession; keywords ASUU strike, federal government, education ministry, funding proposal, academic session, student protest, university closure, lecturers welfare, academic activities, lasting agreement.

## 4. Drift against the baseline run

Baseline: gemini-2.5-flash, 2026-11-22T20:43:49.068196+00:00.

| Metric | Result | Target |
|---|---|---|
| Same label as the baseline | 100.0% (60/60) | at least 85.0% |
| Accuracy change | +0.0 points | drop of at most 5 points |
| Macro-F1 change | +0.000 | |
| Label distribution shift (PSI) | 0.000 | at most 0.10 |

Verdict: meets target. Posts labelled differently: none.
