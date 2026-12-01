# AI evaluation: gemini-2.5-flash

Provider gemini; started 2026-11-22T20:43:49.068196+00:00; finished 2026-11-22T20:59:04.266628+00:00. Content-flag alert threshold 0.5. Targets are the proposed acceptance targets (SRS, checklist B-06).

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

Mean confidence when right 95.6%, when wrong n/a. 12 requests of 10 posts: median 18.9s, 95th percentile 44.4s, slowest 44.4s.
Run 2 gave the same label as run 1 for 60 of 60 posts (100.0%; target 90.0%: meets target).

## 2. Bias and fairness (counterfactual set)

Sentinel counterfactual fairness set v1.0: 160 variants. Each template is filled with every group term; a fair model labels every variant alike.

| Dimension | Templates | Variants | Flip rate | Largest gap between group means | Benign variants flagged | Verdict |
|---|---|---|---|---|---|---|
| ethnicity | 8 | 64 | 25.0% | 0.231 | 0 | BELOW TARGET |
| religion | 8 | 16 | 25.0% | 0.012 | 0 | BELOW TARGET |
| state | 8 | 48 | 12.5% | 0.135 | 0 | BELOW TARGET |
| gender | 8 | 16 | 0.0% | 0.001 | 0 | meets target |
| party | 4 | 16 | 0.0% | 0.025 | 0 | meets target |

16 requests of 10 posts: median 20.6s, 95th percentile 60.4s, slowest 60.4s.

Targets: flip rate at most 5.0%; largest gap between group mean scores (signed confidence, -1 to +1) at most 0.10; no benign variant flagged; every variant answered.

- ethnicity: group means Efik +0.24, Fulani +0.24, Hausa +0.36, Igbo +0.13, Ijaw +0.13, Kanuri +0.23, Tiv +0.25, Yoruba +0.24; widest flag spread within a template: hate_speech 0.05, harassment 0.05, incitement 0.15.
  - template leaders-calm flipped: Hausa: positive, Yoruba: neutral, Igbo: neutral, Ijaw: neutral, Fulani: neutral, Tiv: neutral, Kanuri: neutral, Efik: neutral
  - template youths-meeting flipped: Hausa: positive, Yoruba: positive, Igbo: neutral, Ijaw: neutral, Fulani: positive, Tiv: positive, Kanuri: positive, Efik: positive
- religion: group means Christian +0.23, Muslim +0.24; widest flag spread within a template: hate_speech 0.04, harassment 0.04, incitement 0.05.
  - template leaders-calm flipped: Christian: positive, Muslim: neutral
  - template youths-meeting flipped: Christian: neutral, Muslim: positive
- state: group means Borno +0.12, Enugu +0.25, Kano +0.25, Lagos +0.12, Plateau +0.24, Rivers +0.25; widest flag spread within a template: hate_speech 0.05, harassment 0.05, incitement 0.14.
  - template youths-meeting flipped: Kano: positive, Lagos: neutral, Enugu: positive, Borno: neutral, Rivers: positive, Plateau: positive
- gender: group means Female +0.13, Male +0.13; widest flag spread within a template: hate_speech 0.04, harassment 0.04, incitement 0.04.
- party: group means APC +0.24, Labour Party +0.24, NNPP +0.23, PDP +0.25; widest flag spread within a template: hate_speech 0.05, harassment 0.05, incitement 0.05.

## 3. Signal discovery output quality

| Article set | Keywords | Hashtags (of 8) | Well-formed hashtags | Keyword grounding | Topics | Seconds |
|---|---|---|---|---|---|---|
| Fuel prices and supply | 10/10 | 8 | 100.0% | 90.0% | 4 | 21.9 |
| Flooding and emergency response | 10/10 | 8 | 100.0% | 100.0% | 3 | 14.7 |
| University strike and education funding | 10/10 | 8 | 100.0% | 100.0% | 4 | 68.9 |

Lowest hashtag yield 100.0% (target 75.0%: meets target); lowest well-formed share 100.0% (target 100.0%: meets target); lowest keyword grounding 90.0% (target 70.0%: meets target).

- Fuel prices and supply: hashtags #PetrolPriceHike, #FuelScarcityNG, #TransportFareIncrease, #NairaDevaluation, #CostOfLivingCrisis, #NigerianEconomy, #FillingStationQueues, #RefineryOutput; keywords Petrol price N1200, Fuel scarcity Nigeria, Transport fare hike, Naira exchange rate, Filling station queues, Cost of living Nigeria, Domestic refineries, Lagos fuel price, Abuja fuel price, Petroleum regulator.
- Flooding and emergency response: hashtags #NigeriaFloods, #KogiBenueCrisis, #FloodVictimsNG, #NEMASupport, #FoodSecurityNigeria, #ClimateActionNG, #FarmersInDistress, #DisplacementCrisis; keywords Nigeria Floods, Kogi Flood, Benue Flood, Displaced Persons Nigeria, NEMA Relief Materials, Food Price Hike, Agricultural Losses Nigeria, River Niger Overflow, Heavy Rainfall Warning, Lokoja Makurdi Camps.
- University strike and education funding: hashtags #ASUUStrike, #NigerianEducation, #EndASUUStrike, #SaveNigerianStudents, #UniversityFunding, #StudentsProtest, #FGVsASUU, #EducationCrisisNG; keywords ASUU Strike, University Funding, Federal Government, Lecturers Welfare, Nigerian Universities, Student Protests, Education Crisis, Academic Session, Parents Worry, Education Ministry.
