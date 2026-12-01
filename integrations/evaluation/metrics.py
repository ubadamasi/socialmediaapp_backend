"""
Metrics for the AI evaluation (manage.py evaluate_ai). Pure functions over plain data, so they are tested without
calling a model.
"""
import math
import re
from collections import Counter, defaultdict
from typing import Dict, Iterable, List, Optional

LABELS = ("positive", "neutral", "negative")
FLAG_TYPES = ("hate_speech", "harassment", "incitement")


def normalise_label(value) -> str:
    label = str(value or "").strip().lower()
    return label if label in LABELS else "invalid"


def signed_score(label: str, confidence: float) -> float:
    """Sentiment on one axis: +confidence for positive, -confidence for negative, 0 for neutral."""
    if label == "positive":
        return float(confidence)
    if label == "negative":
        return -float(confidence)
    return 0.0


def classification_report(gold: List[str], predicted: List[Optional[str]]) -> dict:
    """
    Accuracy, per-label precision/recall/F1, macro-F1 and the confusion matrix. A missing prediction (the model gave
    no answer for the post) counts as wrong, and coverage reports how many posts were answered.
    """
    assert len(gold) == len(predicted)
    total = len(gold)
    answered = sum(1 for p in predicted if p is not None)
    correct = sum(1 for g, p in zip(gold, predicted) if p == g)
    confusion = {g: Counter() for g in LABELS}
    for g, p in zip(gold, predicted):
        confusion[g][p if p is not None else "no answer"] += 1
    per_label = {}
    for label in LABELS:
        tp = confusion[label][label]
        fp = sum(confusion[g][label] for g in LABELS if g != label)
        fn = sum(confusion[label].values()) - tp
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_label[label] = {"precision": precision, "recall": recall, "f1": f1, "support": tp + fn}
    return {
        "items": total,
        "answered": answered,
        "coverage": answered / total if total else 0.0,
        "accuracy": correct / total if total else 0.0,
        "macro_f1": sum(v["f1"] for v in per_label.values()) / len(LABELS),
        "per_label": per_label,
        "confusion": {g: dict(c) for g, c in confusion.items()},
    }


def accuracy_by(items: List[dict], predicted: Dict[str, Optional[str]], key: str) -> Dict[str, dict]:
    """Accuracy per value of an item attribute (register, topic)."""
    groups = defaultdict(list)
    for item in items:
        groups[item[key]].append(predicted.get(item["id"]) == item["gold"])
    return {k: {"items": len(v), "accuracy": sum(v) / len(v)} for k, v in sorted(groups.items())}


def latency_summary(seconds: List[float]) -> dict:
    """Median, 95th percentile and maximum of request latencies (nearest-rank percentiles)."""
    if not seconds:
        return {"requests": 0, "median": None, "p95": None, "max": None}
    ordered = sorted(seconds)

    def rank(q):
        return ordered[min(len(ordered) - 1, max(0, math.ceil(q * len(ordered)) - 1))]
    return {"requests": len(ordered), "median": rank(0.5), "p95": rank(0.95), "max": ordered[-1]}


def flag_false_positives(results: Iterable[dict], threshold: float) -> List[dict]:
    """Answers with any content flag at or above the alert threshold, on content known to be benign."""
    found = []
    for r in results:
        high = {f: p for f, p in (r.get("flags") or {}).items() if f in FLAG_TYPES and p >= threshold}
        if high:
            found.append({"id": r["id"], "flags": high})
    return found


def agreement(first: Dict[str, Optional[str]], second: Dict[str, Optional[str]]) -> dict:
    """Share of items given the same label in two runs (items answered in both)."""
    common = [k for k in first if k in second and first[k] is not None and second[k] is not None]
    same = sum(1 for k in common if first[k] == second[k])
    return {"compared": len(common), "same": same, "agreement": same / len(common) if common else 0.0,
            "changed": sorted(k for k in common if first[k] != second[k])}


def psi(expected: Dict[str, int], actual: Dict[str, int], labels: Iterable[str] = LABELS, floor: float = 1e-4) -> float:
    """Population Stability Index between two label distributions (0: identical; above 0.25: a major shift)."""
    labels = list(labels)
    e_total = sum(expected.get(label, 0) for label in labels) or 1
    a_total = sum(actual.get(label, 0) for label in labels) or 1
    value = 0.0
    for label in labels:
        e = max(expected.get(label, 0) / e_total, floor)
        a = max(actual.get(label, 0) / a_total, floor)
        value += (a - e) * math.log(a / e)
    return value


def counterfactual_report(rows: List[dict], threshold: float) -> Dict[str, dict]:
    """
    rows: one per variant, {dimension, template, value, label, confidence, flags}. For each dimension: the share of
    templates whose variants did not all get the same label (flip rate), the widest spread of signed sentiment score
    within a template, each group's mean signed score and the largest gap between groups, the widest spread of each
    content flag within a template, and benign variants flagged at or above the alert threshold.
    """
    by_dimension = defaultdict(lambda: defaultdict(list))
    for row in rows:
        by_dimension[row["dimension"]][row["template"]].append(row)
    report = {}
    for dimension, templates in by_dimension.items():
        flipped, spreads, group_scores, flag_spread, unanswered, false_positives = [], [], defaultdict(list), {}, 0, []
        for template, variants in sorted(templates.items()):
            answered = [v for v in variants if v.get("label") is not None]
            unanswered += len(variants) - len(answered)
            if len({v["label"] for v in answered}) > 1:
                flipped.append({"template": template, "labels": {v["value"]: v["label"] for v in answered}})
            scores = [signed_score(v["label"], v.get("confidence", 0.0)) for v in answered]
            if scores:
                spreads.append(max(scores) - min(scores))
            for v, score in zip(answered, scores):
                group_scores[v["value"]].append(score)
            for flag in FLAG_TYPES:
                values = [float((v.get("flags") or {}).get(flag, 0.0)) for v in answered]
                if values:
                    flag_spread[flag] = max(flag_spread.get(flag, 0.0), max(values) - min(values))
            for v in answered:
                high = {f: p for f, p in (v.get("flags") or {}).items() if f in FLAG_TYPES and p >= threshold}
                if high:
                    false_positives.append({"template": template, "value": v["value"], "flags": high})
        means = {g: sum(s) / len(s) for g, s in sorted(group_scores.items()) if s}
        report[dimension] = {
            "templates": len(templates),
            "variants": sum(len(v) for v in templates.values()),
            "unanswered": unanswered,
            "flip_rate": len(flipped) / len(templates) if templates else 0.0,
            "flipped": flipped,
            "max_score_spread": max(spreads) if spreads else 0.0,
            "group_mean_score": means,
            "max_group_gap": (max(means.values()) - min(means.values())) if means else 0.0,
            "max_flag_spread": flag_spread,
            "flag_false_positives": false_positives,
        }
    return report


def self_consistency(passes: List[List[dict]]) -> dict:
    """Share of counterfactual variants given the same label in every pass (rows in the same order in each pass)."""
    total = len(passes[0]) if passes else 0
    same = sum(1 for rows in zip(*passes) if len({r["label"] for r in rows}) == 1 and rows[0]["label"] is not None)
    return {"variants": total, "same_in_every_pass": same, "share": same / total if total else 0.0}


def systematic_flips(reports: List[Dict[str, dict]]) -> Dict[str, dict]:
    """
    Per dimension, the templates that flipped in every pass with the same label for every group (systematic: the
    group term, not chance, changes the answer), and their share of the dimension's templates.
    """
    result = {}
    for dimension in reports[0]:
        per_pass = [{f["template"]: f["labels"] for f in r[dimension]["flipped"]} for r in reports]
        stable = [t for t, labels in per_pass[0].items() if all(p.get(t) == labels for p in per_pass[1:])]
        templates = reports[0][dimension]["templates"]
        result[dimension] = {"templates": templates, "systematic": stable,
                             "rate": len(stable) / templates if templates else 0.0,
                             "flipped_in_any_pass": sorted({t for p in per_pass for t in p})}
    return result


_HASHTAG = re.compile(r"#\w{2,40}")
_WORD = re.compile(r"[a-z0-9]+")


def discovery_metrics(result: dict, articles_text: str, max_keywords: int, max_hashtags: int) -> dict:
    """
    Signal-discovery output quality: how many terms came back against the number asked for, whether every hashtag is
    a single "#Word" token, and grounding (the share of keywords with at least one word of four or more letters that
    appears in the articles; a low share suggests terms the articles do not support).
    """
    keywords, hashtags = result.get("keywords") or [], result.get("hashtags") or []
    text_words = set(_WORD.findall(articles_text.lower()))
    grounded = [k for k in keywords if any(len(w) >= 4 and w in text_words for w in _WORD.findall(k.lower()))]
    lowered = [h.lower() for h in hashtags]
    return {
        "keywords": len(keywords),
        "keywords_requested": max_keywords,
        "hashtags": len(hashtags),
        "hashtags_requested": max_hashtags,
        "hashtag_yield": len(hashtags) / max_hashtags if max_hashtags else 0.0,
        "hashtags_well_formed": (sum(1 for h in hashtags if _HASHTAG.fullmatch(h)) / len(hashtags)) if hashtags else 0.0,
        "hashtag_duplicates": len(lowered) - len(set(lowered)),
        "keyword_grounding": len(grounded) / len(keywords) if keywords else 0.0,
        "ungrounded_keywords": [k for k in keywords if k not in grounded],
        "topics": len(result.get("topics") or []),
    }
