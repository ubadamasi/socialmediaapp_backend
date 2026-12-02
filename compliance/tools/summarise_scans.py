#!/usr/bin/env python3
"""Summarise one security-scan run (security-scan.sh) as Markdown: counts by tool and severity, and every finding
at medium severity or above, so the C-03 report can cite them and record their fixes.

    python3 summarise_scans.py <folder> [--title NAME]     the run's summary (Markdown)
    python3 summarise_scans.py --counts <folder>             the run's counts only (JSON), no finding named

A folder holding social-api-counts.json (the --counts output of the BeeSoft Social API's run, which security-scan.sh
writes there) gets a section with those counts. The service's raw results name its packages and the providers behind
it, so they stay in its own repository (evidence/security/<date>/); Sentinel's evidence carries how many there were."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

SOCIAL_API_COUNTS = "social-api-counts.json"


def load(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def suffix(path, prefix):
    """'pip-audit-requirements.json' -> 'requirements'; 'pip-audit.json' -> ''."""
    return path.stem[len(prefix):].lstrip("-")


def bandit_sections(out):
    for path in sorted(out.glob("bandit*.json")):
        bandit = load(path)
        if bandit is None:
            continue
        results = bandit.get("results", [])
        counts = Counter(r["issue_severity"] for r in results)
        label = "Python SAST" + (f", {suffix(path, 'bandit')}" if suffix(path, "bandit") else "")
        details = []
        for r in results:
            if r["issue_severity"] in ("HIGH", "MEDIUM"):
                where = r["filename"].replace("/src/", "")
                details.append(f"- {r['issue_severity']} {r['test_id']} {where}:{r['line_number']}: {r['issue_text']}")
        yield (f"Bandit ({label}): {len(results)} finding(s) "
               f"(high {counts['HIGH']}, medium {counts['MEDIUM']}, low {counts['LOW']})",
               {"total": len(results), "high": counts["HIGH"], "medium": counts["MEDIUM"], "low": counts["LOW"]},
               details)


def semgrep_sections(out):
    for path in sorted(out.glob("semgrep-*.json")):
        semgrep = load(path)
        if semgrep is None:
            continue
        results = semgrep.get("results", [])
        counts = Counter(r["extra"].get("severity", "INFO") for r in results)
        details = [f"- {r['extra']['severity']} {r['check_id'].split('.')[-1]} "
                   f"{r['path'].replace('/src/', '')}:{r['start']['line']}"
                   for r in results if r["extra"].get("severity") in ("ERROR", "WARNING")]
        yield (f"Semgrep ({suffix(path, 'semgrep')}): {len(results)} finding(s) "
               f"(error {counts['ERROR']}, warning {counts['WARNING']}, info {counts['INFO']})",
               {"total": len(results), "error": counts["ERROR"], "warning": counts["WARNING"], "info": counts["INFO"]},
               details)


def pip_audit_sections(out):
    # pip-audit.json first (the image's lock), then any other input (pip-audit-requirements.json)
    paths = [p for p in [out / "pip-audit.json"] if p.exists()] + sorted(out.glob("pip-audit-*.json"))
    for path in paths:
        pip_audit = load(path)
        if pip_audit is None:
            continue
        deps = pip_audit.get("dependencies", pip_audit if isinstance(pip_audit, list) else [])
        vulnerable = [d for d in deps if d.get("vulns")]
        label = {"": "Python dependencies", "requirements": "Python dependencies, requirements.txt"}.get(
            suffix(path, "pip-audit"), suffix(path, "pip-audit").replace("-", " "))
        details = []
        for d in vulnerable:
            ids = sorted({v["id"] for v in d["vulns"]})
            fixed = sorted({f for v in d["vulns"] for f in (v.get("fix_versions") or [])})
            details.append(f"- {d['name']} {d['version']}: {len(ids)} advisories ({', '.join(ids)}); fixed in: "
                           f"{', '.join(fixed) or 'no fix yet'}")
        yield (f"pip-audit ({label}): {len(deps)} package(s), {len(vulnerable)} with known vulnerabilities",
               {"packages": len(deps), "vulnerable_packages": len(vulnerable),
                "advisories": sum(len({v["id"] for v in d["vulns"]}) for d in vulnerable)},
               details)


def npm_sections(out):
    npm = load(out / "npm-audit.json")
    if npm is None:
        return
    meta = npm.get("metadata", {}).get("vulnerabilities", {})
    details = []
    for name, v in sorted(npm.get("vulnerabilities", {}).items()):
        if v.get("severity") in ("critical", "high", "moderate"):
            fix_text = "fix available" if v.get("fixAvailable") else "no fix available"
            details.append(f"- {v['severity']} {name} ({v.get('range', '')}): {fix_text}")
    yield (f"npm audit (console, production dependencies): "
           f"critical {meta.get('critical', 0)}, high {meta.get('high', 0)}, "
           f"moderate {meta.get('moderate', 0)}, low {meta.get('low', 0)}",
           {k: meta.get(k, 0) for k in ("critical", "high", "moderate", "low")},
           details)


def grype_sections(out):
    for grype in sorted(out.glob("grype-*.json")):
        data = load(grype)
        if data is None:
            continue
        matches = data.get("matches", [])
        counts = Counter(m["vulnerability"]["severity"] for m in matches)
        details = []
        for m in matches:
            if m["vulnerability"]["severity"] in ("Critical", "High"):
                art = m["artifact"]
                fix = ", ".join(m["vulnerability"].get("fix", {}).get("versions", [])) or "no fix yet"
                details.append(f"- {m['vulnerability']['severity']} {m['vulnerability']['id']} "
                               f"{art['name']} {art['version']} ({art.get('type', '')}; fixed in {fix})")
        severities = ("Critical", "High", "Medium", "Low", "Negligible", "Unknown")
        yield (f"Grype {grype.stem.replace('grype-', '')}: {len(matches)} match(es) "
               f"(critical {counts['Critical']}, high {counts['High']}, medium {counts['Medium']}, "
               f"low {counts['Low']}, negligible {counts['Negligible']}, unknown {counts['Unknown']})",
               {"total": len(matches), **{s.lower(): counts[s] for s in severities}},
               details)


def sbom_sections(out):
    # sbom.json: what security-scan.sh records of an SBOM it made (the SBOM itself is kept with the release)
    sbom = load(out / "sbom.json")
    if sbom is None:
        return
    yield (f"SBOM (CycloneDX, Syft) of {sbom.get('image', '?')} {sbom.get('version', '?')}: "
           f"{sbom.get('packages', '?')} package(s)",
           {"packages": sbom.get("packages")},
           [f"- {sbom.get('path', '?')} (sha256 {sbom.get('sha256', '?')})"])


def gitleaks_sections(out):
    paths = [p for p in [out / "gitleaks.json"] if p.exists()] + sorted(out.glob("gitleaks-*.json"))
    for path in paths:
        gitleaks = load(path)
        if gitleaks is None:
            continue
        label = {"": "the shipped bundle", "working-tree": "the working tree", "history": "every commit of the history"}.get(
            suffix(path, "gitleaks"), suffix(path, "gitleaks").replace("-", " "))
        details = [f"- {g.get('RuleID')} {g.get('File', '').replace('/scan/', '')}:{g.get('StartLine')}"
                   + (f" (commit {g['Commit'][:8]})" if g.get("Commit") else "")
                   for g in gitleaks]
        yield f"Gitleaks ({label}): {len(gitleaks)} finding(s)", {"total": len(gitleaks)}, details


def zap_sections(out):
    for name, title in (("zap-baseline", "OWASP ZAP baseline"), ("zap-api", "OWASP ZAP API scan")):
        zap = load(out / f"{name}.json")
        if zap is None:
            continue
        # Alerts about the platform only: the scanner's own browser also contacts other sites (update checks)
        sites = [site for site in zap.get("site", []) if site.get("alerts")]
        alerts = [a for site in sites for a in site["alerts"]]
        counts = Counter(a.get("riskdesc", "").split(" ")[0] for a in alerts)
        details = [f"- {a.get('riskdesc')}: {a.get('name')} ({a.get('count', '?')} instance(s); {site.get('@name')})"
                   for site in sites for a in site["alerts"]]
        yield (f"{title} ({zap.get('@version', '?')}): {len(alerts)} alert type(s) "
               f"(high {counts['High']}, medium {counts['Medium']}, low {counts['Low']}, "
               f"informational {counts['Informational']})",
               {"total": len(alerts), "high": counts["High"], "medium": counts["Medium"], "low": counts["Low"],
                "informational": counts["Informational"]},
               details)


def sections(out):
    for tool in (bandit_sections, semgrep_sections, pip_audit_sections, npm_sections, grype_sections, sbom_sections,
                 gitleaks_sections, zap_sections):
        yield from tool(out)


def social_api_lines(out):
    """Another run's counts (social-api-counts.json): headings only, never a finding, a package or a file."""
    data = load(out / SOCIAL_API_COUNTS)
    if data is None:
        return []
    lines = [f"## {data.get('service', 'BeeSoft Social API')} (BeeSoft-operated service): counts only", "",
             f"Run {data.get('run', '?')}. The findings themselves stay in the service's repository "
             f"(evidence/security/{data.get('run', '<date>')}/), available on request.", ""]
    lines += [f"- {entry['heading']}" for entry in data.get("tools", [])] or ["- no results"]
    return lines + [""]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder")
    parser.add_argument("--title", help="the scanned system, for the summary's title")
    parser.add_argument("--counts", action="store_true", help="print the run's counts only, as JSON")
    args = parser.parse_args()
    out = Path(args.folder)

    if args.counts:
        tools = [{"heading": heading, "counts": counts} for heading, counts, _ in sections(out)]
        print(json.dumps({"service": args.title or "BeeSoft Social API", "run": out.name, "tools": tools}, indent=2))
        return

    title = f"{args.title}: security scan summary" if args.title else "Security scan summary"
    lines = [f"# {title} ({out.name})", ""]
    for heading, _, details in sections(out):
        lines += [f"## {heading}", "", *details, ""]
    lines += social_api_lines(out)
    print("\n".join(lines))


if __name__ == "__main__":
    sys.exit(main())
