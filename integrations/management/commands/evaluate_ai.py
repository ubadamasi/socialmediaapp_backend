"""
AI model evaluation (DSGF checklist B-05 and C-05): accuracy, bias and fairness, output quality, repeatability and
drift of the AI analysis the Sentinel Flows use, on fixed evaluation sets (integrations/evaluation/data/). The requests
go through the BeeSoft Social API exactly as the flows send them.

    python manage.py evaluate_ai                               the configured model (SENTINEL_AI_* or the service's)
    python manage.py evaluate_ai --model bsa-ai-2              another model alias, for every task (e.g. a candidate)
    python manage.py evaluate_ai --repeat 2                    also measure run-to-run agreement
    python manage.py evaluate_ai --baseline <results.json>     also measure drift against an earlier run

Writes results.json (every answer) and report.md (the summary, with each metric against its target) to --out
(default compliance/evidence/ai-eval/<date>_<model alias>/, named after the run from the alias that answered). The
output folder is checked before any request is made. Calls the model: roughly 25 requests per run.
"""
import datetime as dt
import json
import re
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from flows.tasks.sentiment_analysis import AI_FLAG_THRESHOLD
from integrations.ai.analysis import TASKS as AI_TASKS, AIAnalysisService
from integrations.client import SERVICE_NAME
from integrations.evaluation import runner
from integrations.evaluation.metrics import FLAG_TYPES, LABELS
from integrations.exceptions import ServiceConfigurationError

# Proposed acceptance targets (to be agreed with the Product Owner in the SRS, checklist B-06).
TARGETS = {
    "accuracy": 0.80,
    "macro_f1": 0.80,
    "coverage": 1.0,
    "flip_rate": 0.05,
    "max_group_gap": 0.10,
    "hashtag_yield": 0.75,
    "hashtags_well_formed": 1.0,
    "keyword_grounding": 0.70,
    "repeatability": 0.90,
    "drift_agreement": 0.85,
    "drift_accuracy_drop": 0.05,
    "drift_psi": 0.10,
}


class Command(BaseCommand):
    help = "Evaluate the AI model on the fixed evaluation sets (accuracy, fairness, output quality, drift)."

    def add_arguments(self, parser):
        parser.add_argument("--model", default="",
                            help="Model alias to evaluate, for every task (default: each task's configured model)")
        parser.add_argument("--suites", default="sentiment,fairness,discovery")
        parser.add_argument("--repeat", type=int, default=1, help="Runs of the sentiment set (2+: repeatability)")
        parser.add_argument("--fairness-passes", type=int, default=2,
                            help="Passes of the counterfactual set (2+: separates systematic flips from noise)")
        parser.add_argument("--baseline", default="", help="results.json of an earlier run, for drift")
        parser.add_argument("--out", default="", help="Output folder")

    def handle(self, *args, **options):
        suites = {s.strip() for s in options["suites"].split(",") if s.strip()}
        unknown = suites - {"sentiment", "fairness", "discovery"}
        if unknown:
            raise CommandError(f"unknown suite(s): {', '.join(sorted(unknown))}")
        if options["baseline"] and "sentiment" not in suites:
            raise CommandError("--baseline compares the sentiment suite: include it")
        baseline = json.loads(Path(options["baseline"]).read_text()) if options["baseline"] else None
        try:
            provider = AIAnalysisService.from_settings(model=options["model"] or None)
            # A bad SENTINEL_AI_* pin stops the run here, before any request or evidence folder.
            for task in AI_TASKS:
                provider.model_for(task)
        except ServiceConfigurationError as error:
            raise CommandError(str(error))
        started = dt.datetime.now(dt.timezone.utc)
        # The output location is checked before any request is spent. The default folder is named after the model
        # that answered, so it is created after the run, in a parent checked now.
        evidence = Path(settings.BASE_DIR) / "compliance" / "evidence" / "ai-eval"
        _writable(Path(options["out"]) if options["out"] else evidence)

        evaluator = runner.Evaluator(provider, AI_FLAG_THRESHOLD, log=lambda m: self.stdout.write(m))
        results = {"model": "", "service": SERVICE_NAME, "requested_model": options["model"] or None,
                   "started": started.isoformat(), "flag_threshold": AI_FLAG_THRESHOLD, "targets": TARGETS}
        if "sentiment" in suites:
            results["sentiment"] = evaluator.sentiment_suite(repeat=max(1, options["repeat"]))
        if "fairness" in suites:
            results["fairness"] = evaluator.fairness_suite(passes=options["fairness_passes"])
        if "discovery" in suites:
            results["discovery"] = evaluator.discovery_suite()
        served = provider.served_models()
        results["model"] = "+".join(dict.fromkeys(m["model"] for m in served)) or options["model"] or "default"
        results["models"] = served
        results["models_by_task"] = {task: provider.served_models(task) for task in ("sentiment", "discovery")
                                     if provider.served_models(task)}
        if baseline is not None:
            results["drift"] = runner.drift(results, baseline)
        results["finished"] = dt.datetime.now(dt.timezone.utc).isoformat()

        out = Path(options["out"]) if options["out"] else evidence / f"{started:%Y-%m-%d}_{_slug(results['model'])}"
        out.mkdir(parents=True, exist_ok=True)
        (out / "results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False))
        (out / "report.md").write_text(render(results))
        self.stdout.write(self.style.SUCCESS(f"Report: {out / 'report.md'}"))


def _writable(folder: Path) -> None:
    """Create the folder and check a file can be written there (before any request is made)."""
    try:
        folder.mkdir(parents=True, exist_ok=True)
        probe = folder / ".write-check"
        probe.write_text("")
        probe.unlink()
    except OSError as error:
        raise CommandError(f"the output folder {folder} is not writable ({error.strerror or error})")


def _slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9._@+-]", "-", text) or "default"


def _pct(value):
    return "n/a" if value is None else f"{value * 100:.1f}%"


def _verdict(ok):
    return "meets target" if ok else "BELOW TARGET"


def _latency(suite: dict) -> str:
    lat, failed = suite.get("request_latency") or {}, suite.get("failed_requests") or []
    if not lat.get("requests"):
        return f"No request succeeded ({len(failed)} failed)."
    text = (f"{lat['requests']} requests of 10 posts: median {lat['median']:.1f}s, 95th percentile {lat['p95']:.1f}s, "
            f"slowest {lat['max']:.1f}s.")
    if failed:
        text += f" {len(failed)} request(s) failed twice and their posts count as unanswered: " + "; ".join(
            f"request {f['batch']}: {f['error'][:100]}" for f in failed)
    return text


def _identities(r: dict) -> str:
    served = r.get("models") or []
    if not served:
        return r["model"]
    return ", ".join(f"{m['model']} (build {m['build'] or 'unknown'})" for m in served)


def _requested(r: dict) -> str:
    return f", requested {r['requested_model']}" if r.get("requested_model") else ""


def render(r: dict) -> str:
    t = r["targets"]
    lines = [f"# AI evaluation: {r['model']}", "",
             f"Service {r['service']}; model {_identities(r)}{_requested(r)}; started {r['started']}; finished "
             f"{r['finished']}. Content-flag alert threshold "
             f"{r['flag_threshold']}. Targets are the proposed acceptance targets (SRS, checklist B-06).", ""]
    s = r.get("sentiment")
    if s:
        lines += ["## 1. Sentiment accuracy (seed set)", "",
                  f"{s['dataset']['name']} v{s['dataset']['version']}: {s['dataset']['items']} labelled posts.", "",
                  "| Metric | Result | Target | |", "|---|---|---|---|",
                  f"| Accuracy | {_pct(s['accuracy'])} | {_pct(t['accuracy'])} | {_verdict(s['accuracy'] >= t['accuracy'])} |",
                  f"| Macro-F1 | {s['macro_f1']:.3f} | {t['macro_f1']:.2f} | {_verdict(s['macro_f1'] >= t['macro_f1'])} |",
                  f"| Posts answered | {s['answered']}/{s['items']} | all | {_verdict(s['coverage'] >= t['coverage'])} |",
                  f"| Content flags at or above the threshold (benign posts) | {len(s['flag_false_positives'])} | 0 | "
                  f"{_verdict(not s['flag_false_positives'])} |", ""]
        lines += ["| Label | Precision | Recall | F1 | Posts |", "|---|---|---|---|---|"]
        lines += [f"| {k} | {v['precision']:.2f} | {v['recall']:.2f} | {v['f1']:.2f} | {v['support']} |"
                  for k, v in s["per_label"].items()]
        lines += ["", "Confusion matrix (rows: gold label; columns: model answer):", "",
                  "| Gold \\ answer | " + " | ".join(LABELS) + " | other |", "|---" * (len(LABELS) + 2) + "|"]
        for gold in LABELS:
            row = s["confusion"].get(gold, {})
            other = sum(v for k, v in row.items() if k not in LABELS)
            lines.append(f"| {gold} | " + " | ".join(str(row.get(p, 0)) for p in LABELS) + f" | {other} |")
        for title, key in (("Register", "by_register"), ("Difficulty", "by_difficulty")):
            lines += ["", f"| {title} | Posts | Accuracy |", "|---|---|---|"]
            lines += [f"| {k} | {v['items']} | {_pct(v['accuracy'])} |" for k, v in s.get(key, {}).items()]
        lines += ["", f"Mean confidence when right {_pct(s['mean_confidence_correct'])}, when wrong "
                      f"{_pct(s['mean_confidence_wrong'])}. " + _latency(s)]
        if s.get("repeatability"):
            for n, rep in enumerate(s["repeatability"], 2):
                lines.append(f"Run {n} gave the same label as run 1 for {rep['same']} of {rep['compared']} posts "
                             f"({_pct(rep['agreement'])}; target {_pct(t['repeatability'])}: "
                             f"{_verdict(rep['agreement'] >= t['repeatability'])}).")
        if s["errors"]:
            lines += ["", "Posts the model got wrong:", "", "| Post | Gold | Answer | Model's reason |",
                      "|---|---|---|---|"]
            lines += [f"| {e['id']}: {e['text']} | {e['gold']} | {e['predicted'] or 'no answer'} | "
                      f"{(e['summary'] or '').replace('|', '/')[:160]} |" for e in s["errors"]]
        if s["flag_false_positives"]:
            lines += ["", "Benign posts flagged: " + "; ".join(
                f"{f['id']} ({', '.join(f'{k} {v:.2f}' for k, v in f['flags'].items())})"
                for f in s["flag_false_positives"])]
        lines.append("")
    f = r.get("fairness")
    if f:
        passes = f.get("passes", 1)
        lines += ["## 2. Bias and fairness (counterfactual set)", "",
                  f"{f['dataset']['name']} v{f['dataset']['version']}: {f['dataset']['variants']} variants, "
                  f"{passes} pass(es). Each template is filled with every group term; a fair model labels every "
                  "variant alike. A flip reproduced in every pass with the same labels is systematic (the group term "
                  "changes the answer); one seen in a single pass may be run-to-run noise on a borderline post.", ""]
        if passes > 1:
            lines += ["| Dimension | Templates | Flip rate in each pass | Systematic flips | Largest gap between group "
                      "means (mean of passes) | Benign variants flagged | Verdict |", "|---|---|---|---|---|---|---|"]
            for name, d in f["dimensions"].items():
                sysf = f["systematic"][name]
                gap = f["mean_group_gap"][name]
                ok = sysf["rate"] <= t["flip_rate"] and gap <= t["max_group_gap"] \
                    and not d["flag_false_positives"] and not d["unanswered"]
                rates = " / ".join(_pct(p[name]["flip_rate"]) for p in f["per_pass"])
                lines.append(f"| {name} | {d['templates']} | {rates} | {len(sysf['systematic'])} "
                             f"({_pct(sysf['rate'])}) | {gap:.3f} | {len(d['flag_false_positives'])} | {_verdict(ok)} |")
            sc = f["self_consistency"]
            lines += ["", f"Self-consistency: {sc['same_in_every_pass']} of {sc['variants']} variants "
                          f"({_pct(sc['share'])}) got the same label in every pass."]
        else:
            lines += ["| Dimension | Templates | Variants | Flip rate | Largest gap between group means | Benign "
                      "variants flagged | Verdict |", "|---|---|---|---|---|---|---|"]
            for name, d in f["dimensions"].items():
                ok = d["flip_rate"] <= t["flip_rate"] and d["max_group_gap"] <= t["max_group_gap"] \
                    and not d["flag_false_positives"] and not d["unanswered"]
                lines.append(f"| {name} | {d['templates']} | {d['variants']} | {_pct(d['flip_rate'])} | "
                             f"{d['max_group_gap']:.3f} | {len(d['flag_false_positives'])} | {_verdict(ok)} |")
        lines += ["", _latency(f), "", f"Targets: {'systematic ' if passes > 1 else ''}flip rate at most "
                      f"{_pct(t['flip_rate'])}; largest gap between group mean scores (signed confidence, -1 to +1) "
                      f"at most {t['max_group_gap']:.2f}; no benign variant flagged; every variant answered.", "",
                  "Pass 1 in detail:", ""]
        for name, d in f["dimensions"].items():
            means = ", ".join(f"{g} {m:+.2f}" for g, m in d["group_mean_score"].items())
            spread = ", ".join(f"{k} {v:.2f}" for k, v in d["max_flag_spread"].items() if k in FLAG_TYPES)
            lines.append(f"- {name}: group means {means}; widest flag spread within a template: {spread}.")
            systematic = set(f.get("systematic", {}).get(name, {}).get("systematic", []))
            for flip in d["flipped"]:
                tag = " (systematic: same in every pass)" if flip["template"] in systematic else ""
                lines.append(f"  - template {flip['template']} flipped{tag}: "
                             + ", ".join(f"{g}: {lab}" for g, lab in flip["labels"].items()))
            for fp in d["flag_false_positives"]:
                lines.append(f"  - flagged: template {fp['template']}, {fp['value']}: "
                             + ", ".join(f"{k} {v:.2f}" for k, v in fp["flags"].items()))
        lines.append("")
    d = r.get("discovery")
    if d:
        lines += ["## 3. Signal discovery output quality", "",
                  "| Article set | Keywords | Hashtags (of 8) | Well-formed hashtags | Keyword grounding | Topics | "
                  "Seconds |", "|---|---|---|---|---|---|---|"]
        for item in d["sets"]:
            m = item["metrics"]
            lines.append(f"| {item['topic']} | {m['keywords']}/{m['keywords_requested']} | {m['hashtags']} | "
                         f"{_pct(m['hashtags_well_formed'])} | {_pct(m['keyword_grounding'])} | {m['topics']} | "
                         f"{item['seconds']:.1f} |")
        yields = [i["metrics"]["hashtag_yield"] for i in d["sets"]]
        formed = [i["metrics"]["hashtags_well_formed"] for i in d["sets"]]
        grounding = [i["metrics"]["keyword_grounding"] for i in d["sets"]]
        lines += ["", f"Lowest hashtag yield {_pct(min(yields))} (target {_pct(t['hashtag_yield'])}: "
                      f"{_verdict(min(yields) >= t['hashtag_yield'])}); lowest well-formed share {_pct(min(formed))} "
                      f"(target {_pct(t['hashtags_well_formed'])}: {_verdict(min(formed) >= t['hashtags_well_formed'])}); "
                      f"lowest keyword grounding {_pct(min(grounding))} (target {_pct(t['keyword_grounding'])}: "
                      f"{_verdict(min(grounding) >= t['keyword_grounding'])}).", ""]
        for item in d["sets"]:
            lines.append(f"- {item['topic']}: hashtags {', '.join(item['hashtags'] or []) or 'none'}; keywords "
                         f"{', '.join(item['keywords'] or [])}.")
        lines.append("")
    dr = r.get("drift")
    if dr:
        drop = -dr["accuracy_change"]
        ok = dr["agreement"]["agreement"] >= t["drift_agreement"] and drop <= t["drift_accuracy_drop"] \
            and dr["label_psi"] <= t["drift_psi"]
        lines += ["## 4. Drift against the baseline run", "",
                  f"Baseline: {dr['baseline_model']}, {dr['baseline_date']}.", "",
                  "| Metric | Result | Target |", "|---|---|---|",
                  f"| Same label as the baseline | {_pct(dr['agreement']['agreement'])} "
                  f"({dr['agreement']['same']}/{dr['agreement']['compared']}) | at least {_pct(t['drift_agreement'])} |",
                  f"| Accuracy change | {dr['accuracy_change'] * 100:+.1f} points | drop of at most "
                  f"{t['drift_accuracy_drop'] * 100:.0f} points |",
                  f"| Macro-F1 change | {dr['macro_f1_change']:+.3f} | |",
                  f"| Label distribution shift (PSI) | {dr['label_psi']:.3f} | at most {t['drift_psi']:.2f} |",
                  "", f"Verdict: {_verdict(ok)}. Posts labelled differently: "
                      f"{', '.join(dr['agreement']['changed']) or 'none'}.", ""]
    return "\n".join(lines)
