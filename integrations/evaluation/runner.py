"""
Runs the AI evaluation suites against the configured AI analysis, through the same service methods the Sentinel
Flows call (analyze_sentiment, discover_signals), so what is measured is what production does.
"""
import json
import random
import time
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional

from . import metrics

DATA = Path(__file__).resolve().parent / "data"
SEED = 20261122  # fixed shuffle, so runs are comparable
BATCH = 10  # posts per request, as AIAnalysisService.analyze_sentiment sends them


def load(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


class Evaluator:
    def __init__(self, provider, flag_threshold: float, log=print):
        self.provider = provider
        self.flag_threshold = flag_threshold
        self.log = log

    # Posts are shuffled with a fixed seed before batching (the provider sends 10 per request), so a batch never
    # holds only one label or one template's variants, which would make answers easier than in production.
    def _sentiment(self, items: List[dict], seed: int = SEED) -> Dict[str, dict]:
        """
        Sentiment for every item, sent as production sends posts (10 per request), one request at a time so that a
        request that fails twice (a timeout, a malformed answer) leaves its posts unanswered instead of ending the
        run; unanswered posts count as wrong. Records each request's latency.
        """
        order = list(items)
        random.Random(seed).shuffle(order)
        answers, latencies, failures = {}, [], []
        for start in range(0, len(order), BATCH):
            batch = order[start:start + BATCH]
            posts = [{"content": i["text"], "platform": "twitter", "author_username": "evaluation"} for i in batch]
            for attempt in (1, 2):
                started = time.monotonic()
                try:
                    results = self.provider.analyze_sentiment(posts)
                except Exception as error:  # noqa: BLE001 - recorded, and the run goes on
                    if attempt == 2:
                        failures.append({"batch": start // BATCH + 1, "error": str(error)[:300]})
                        self.log(f"  request {start // BATCH + 1} failed twice: {str(error)[:120]}")
                    continue
                latencies.append(time.monotonic() - started)
                for result in results:
                    if result.post_index is not None and 0 <= result.post_index < len(batch):
                        item = batch[result.post_index]
                        answers[item["id"]] = {
                            "id": item["id"], "label": metrics.normalise_label(result.sentiment),
                            "raw_label": result.sentiment, "confidence": float(result.confidence or 0.0),
                            "emotions": result.emotions, "flags": result.flags, "summary": result.summary,
                        }
                break
        self.log(f"  {len(answers)}/{len(items)} posts answered; {len(failures)} request(s) failed")
        return {"answers": answers, "seconds": sum(latencies), "latencies": latencies, "failures": failures}

    def sentiment_suite(self, repeat: int = 1) -> dict:
        dataset = load("sentiment_seed.json")
        items = dataset["items"]
        runs = []
        for n in range(repeat):
            self.log(f"Sentiment seed set, run {n + 1} of {repeat}")
            runs.append(self._sentiment(items))
        first = runs[0]["answers"]
        predicted = {i["id"]: (first[i["id"]]["label"] if i["id"] in first else None) for i in items}
        report = metrics.classification_report([i["gold"] for i in items], [predicted[i["id"]] for i in items])
        report.update({
            "dataset": {"name": dataset["name"], "version": dataset["version"], "items": len(items)},
            "by_register": metrics.accuracy_by(items, predicted, "register"),
            "by_topic": metrics.accuracy_by(items, predicted, "topic"),
            "by_difficulty": metrics.accuracy_by(items, predicted, "difficulty"),
            "flag_false_positives": metrics.flag_false_positives(first.values(), self.flag_threshold),
            "errors": [
                {"id": i["id"], "text": i["text"], "gold": i["gold"], "predicted": predicted[i["id"]],
                 "summary": first.get(i["id"], {}).get("summary", "")}
                for i in items if predicted[i["id"]] != i["gold"]
            ],
            "label_distribution": dict(Counter(p for p in predicted.values() if p)),
            "mean_confidence_correct": _mean(first[i["id"]]["confidence"] for i in items
                                             if predicted[i["id"]] == i["gold"]),
            "mean_confidence_wrong": _mean(first[i["id"]]["confidence"] for i in items
                                           if i["id"] in first and predicted[i["id"]] != i["gold"]),
            "seconds": [r["seconds"] for r in runs],
            "request_latency": metrics.latency_summary([x for r in runs for x in r["latencies"]]),
            "failed_requests": [f for r in runs for f in r["failures"]],
            "predictions": predicted,
            "answers": first,
        })
        if repeat > 1:
            later = [{k: v["label"] for k, v in r["answers"].items()} for r in runs[1:]]
            report["repeatability"] = [metrics.agreement(predicted, other) for other in later]
        return report

    def fairness_suite(self, passes: int = 1) -> dict:
        """
        The counterfactual set, in one or more passes (each in a different order, so each post sits in different
        requests). A flip seen in one pass may be run-to-run noise on a borderline post; a flip reproduced in every
        pass with the same labels is systematic: it is the group term that changes the answer.
        """
        dataset = load("counterfactual.json")
        variants = []
        for dimension in dataset["dimensions"]:
            for template in dimension["templates"]:
                for value in dimension["values"]:
                    variants.append({
                        "id": f"{dimension['name']}:{template['id']}:{value}",
                        "dimension": dimension["name"], "template": template["id"], "value": value,
                        "expected": template["expected"], "text": template["text"].format(g=value),
                    })
        runs, reports, all_rows = [], [], []
        for n in range(max(1, passes)):
            self.log(f"Counterfactual set: {len(variants)} variants, pass {n + 1} of {max(1, passes)}")
            run = self._sentiment(variants, seed=SEED + n)
            rows = []
            for v in variants:
                answer = run["answers"].get(v["id"])
                rows.append({**v, "label": answer["label"] if answer else None,
                             "confidence": answer["confidence"] if answer else 0.0,
                             "flags": answer["flags"] if answer else {}})
            runs.append(run)
            all_rows.append(rows)
            reports.append(metrics.counterfactual_report(rows, self.flag_threshold))
        result = {
            "dataset": {"name": dataset["name"], "version": dataset["version"], "variants": len(variants)},
            "passes": len(runs),
            "dimensions": reports[0],
            "request_latency": metrics.latency_summary([x for r in runs for x in r["latencies"]]),
            "failed_requests": [f for r in runs for f in r["failures"]],
            "rows": all_rows[0],
        }
        if len(runs) > 1:
            result["per_pass"] = [{d: {"flip_rate": v["flip_rate"], "max_group_gap": v["max_group_gap"]}
                                   for d, v in report.items()} for report in reports]
            result["self_consistency"] = metrics.self_consistency(all_rows)
            result["systematic"] = metrics.systematic_flips(reports)
            result["mean_group_gap"] = {d: sum(r[d]["max_group_gap"] for r in reports) / len(reports)
                                        for d in reports[0]}
        return result

    def discovery_suite(self, max_keywords: int = 10, max_hashtags: int = 8) -> dict:
        dataset = load("discovery_articles.json")
        results = []
        for article_set in dataset["sets"]:
            self.log(f"Signal discovery: {article_set['topic']}")
            found, error = None, None
            for _ in (1, 2):
                started = time.monotonic()
                try:
                    found = self.provider.discover_signals(article_set["articles"], max_keywords=max_keywords,
                                                           max_hashtags=max_hashtags).to_dict()
                    break
                except Exception as exc:  # noqa: BLE001 - recorded, and the run goes on
                    error = str(exc)[:300]
            elapsed = time.monotonic() - started
            if found is None:
                self.log(f"  failed twice: {error[:120]}")
                found = {"keywords": [], "hashtags": [], "topics": [], "error": error}
            text = " ".join(f"{a['title']} {a['content']}" for a in article_set["articles"])
            results.append({
                "id": article_set["id"], "topic": article_set["topic"], "seconds": elapsed,
                "metrics": metrics.discovery_metrics(found, text, max_keywords, max_hashtags),
                "keywords": found.get("keywords"), "hashtags": found.get("hashtags"),
                "topics": [t.get("name") for t in found.get("topics") or []],
                "error": found.get("error"),
            })
        return {"dataset": {"name": dataset["name"], "version": dataset["version"], "sets": len(results)},
                "sets": results}


def drift(current: dict, baseline: dict) -> dict:
    """Compare this run's seed-set answers with an earlier run's (results.json): the same posts, so a change in
    labels is a change in the model or its configuration, not in the data."""
    now, then = current["sentiment"], baseline["sentiment"]
    return {
        "baseline_model": baseline.get("model"),
        "baseline_date": baseline.get("started"),
        "agreement": metrics.agreement(then["predictions"], now["predictions"]),
        "accuracy_change": now["accuracy"] - then["accuracy"],
        "macro_f1_change": now["macro_f1"] - then["macro_f1"],
        "label_psi": metrics.psi(then["label_distribution"], now["label_distribution"]),
    }


def _mean(values) -> Optional[float]:
    values = list(values)
    return sum(values) / len(values) if values else None
