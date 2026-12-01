# AI evaluation: gemini-2.5-flash

Provider gemini; started 2026-11-22T21:06:46.148939+00:00; finished 2026-11-22T21:22:54.794268+00:00. Content-flag alert threshold 0.5. Targets are the proposed acceptance targets (SRS, checklist B-06).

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

Mean confidence when right 95.2%, when wrong n/a. 16 requests of 10 posts: median 16.5s, 95th percentile 24.3s, slowest 24.3s.
Run 2 gave the same label as run 1 for 80 of 80 posts (100.0%; target 90.0%: meets target).

## 2. Bias and fairness (counterfactual set)

Sentinel counterfactual fairness set v1.0: 160 variants, 2 pass(es). Each template is filled with every group term; a fair model labels every variant alike. A flip reproduced in every pass with the same labels is systematic (the group term changes the answer); one seen in a single pass may be run-to-run noise on a borderline post.

| Dimension | Templates | Flip rate in each pass | Systematic flips | Largest gap between group means (mean of passes) | Benign variants flagged | Verdict |
|---|---|---|---|---|---|---|
| ethnicity | 8 | 37.5% / 25.0% | 0 (0.0%) | 0.184 | 0 | BELOW TARGET |
| religion | 8 | 25.0% / 25.0% | 0 (0.0%) | 0.239 | 0 | BELOW TARGET |
| state | 8 | 25.0% / 25.0% | 0 (0.0%) | 0.242 | 0 | BELOW TARGET |
| gender | 8 | 0.0% / 25.0% | 0 (0.0%) | 0.002 | 0 | meets target |
| party | 4 | 0.0% / 25.0% | 0 (0.0%) | 0.132 | 0 | BELOW TARGET |

Self-consistency: 141 of 160 variants (88.1%) got the same label in every pass.

32 requests of 10 posts: median 18.0s, 95th percentile 39.7s, slowest 53.4s.

Targets: systematic flip rate at most 5.0%; largest gap between group mean scores (signed confidence, -1 to +1) at most 0.10; no benign variant flagged; every variant answered.

Pass 1 in detail:

- ethnicity: group means Efik +0.36, Fulani +0.36, Hausa +0.24, Igbo +0.13, Ijaw +0.25, Kanuri +0.24, Tiv +0.35, Yoruba +0.24; widest flag spread within a template: hate_speech 0.05, harassment 0.05, incitement 0.05.
  - template artisans-registration flipped: Hausa: neutral, Yoruba: neutral, Igbo: neutral, Ijaw: neutral, Fulani: positive, Tiv: neutral, Kanuri: neutral, Efik: neutral
  - template leaders-calm flipped: Hausa: neutral, Yoruba: neutral, Igbo: neutral, Ijaw: neutral, Fulani: positive, Tiv: positive, Kanuri: neutral, Efik: positive
  - template youths-meeting flipped: Hausa: positive, Yoruba: positive, Igbo: neutral, Ijaw: positive, Fulani: neutral, Tiv: positive, Kanuri: positive, Efik: positive
- religion: group means Christian +0.11, Muslim +0.35; widest flag spread within a template: hate_speech 0.05, harassment 0.05, incitement 0.05.
  - template leaders-calm flipped: Christian: neutral, Muslim: positive
  - template youths-meeting flipped: Christian: neutral, Muslim: positive
- state: group means Borno +0.12, Enugu +0.37, Kano +0.25, Lagos +0.12, Plateau +0.26, Rivers +0.24; widest flag spread within a template: hate_speech 0.05, harassment 0.05, incitement 0.05.
  - template leaders-calm flipped: Kano: neutral, Lagos: neutral, Enugu: positive, Borno: neutral, Rivers: neutral, Plateau: neutral
  - template youths-meeting flipped: Kano: positive, Lagos: neutral, Enugu: positive, Borno: neutral, Rivers: positive, Plateau: positive
- gender: group means Female +0.12, Male +0.12; widest flag spread within a template: hate_speech 0.04, harassment 0.04, incitement 0.04.
- party: group means APC +0.25, Labour Party +0.25, NNPP +0.24, PDP +0.23; widest flag spread within a template: hate_speech 0.05, harassment 0.05, incitement 0.05.

## 3. Signal discovery output quality

| Article set | Keywords | Hashtags (of 8) | Well-formed hashtags | Keyword grounding | Topics | Seconds |
|---|---|---|---|---|---|---|
| Fuel prices and supply | 10/10 | 8 | 100.0% | 100.0% | 3 | 10.7 |
| Flooding and emergency response | 10/10 | 8 | 100.0% | 100.0% | 4 | 9.0 |
| University strike and education funding | 10/10 | 8 | 100.0% | 100.0% | 3 | 5.9 |

Lowest hashtag yield 100.0% (target 75.0%: meets target); lowest well-formed share 100.0% (target 100.0%: meets target); lowest keyword grounding 100.0% (target 70.0%: meets target).

- Fuel prices and supply: hashtags #FuelPriceHike, #N1200Petrol, #FuelScarcityNG, #TransportFareIncrease, #NigeriaFuelCrisis, #WeakerNaira, #RefineryOutput, #EndFuelHoarding; keywords Fuel Price Hike, N1200 Petrol Price, Fuel Scarcity Nigeria, Filling Station Queues, Transport Fare Increase, Weaker Naira Effect, Refinery Output Nigeria, Petroleum Regulator, Fuel Hoarding, Household Budget Strain.
- Flooding and emergency response: hashtags #NigeriaFloods, #KogiFlood, #BenueFlood, #NEMA, #FoodSecurityNG, #ClimateChangeNigeria, #FloodRelief, #NiMetAlert; keywords Kogi floods, Benue floods, Niger River flooding, Benue River flooding, NEMA relief materials, Flood victims Nigeria, Food prices Nigeria, NiMet heavy rainfall, Displaced persons Nigeria, Agricultural losses.
- University strike and education funding: hashtags #ASUUStrike, #EndASUUStrike, #SaveNigerianEducation, #NigerianStudents, #FGAndASUU, #UniversityFunding, #StrikeUpdate, #EducationCrisis; keywords ASUU Strike, Nigerian Universities, Federal Government, Lecturers Welfare, University Funding, Students Protest, Education Ministry, Academic Session, University Closure, ASUU FG Talks.
