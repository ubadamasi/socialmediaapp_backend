#!/usr/bin/env python3
"""Summarise one security-scan run (security-scan.sh) as Markdown: counts by tool and severity, and every finding
at medium severity or above, so the C-03 report can cite them and record their fixes."""
import json
import sys
from collections import Counter
from pathlib import Path


def load(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def main(folder):
    out = Path(folder)
    lines = [f"# Security scan summary ({out.name})", ""]

    bandit = load(out / "bandit.json")
    if bandit is not None:
        results = bandit.get("results", [])
        counts = Counter(r["issue_severity"] for r in results)
        lines += [f"## Bandit (Python SAST): {len(results)} finding(s) "
                  f"(high {counts['HIGH']}, medium {counts['MEDIUM']}, low {counts['LOW']})", ""]
        for r in results:
            if r["issue_severity"] in ("HIGH", "MEDIUM"):
                where = r["filename"].replace("/src/", "")
                lines.append(f"- {r['issue_severity']} {r['test_id']} {where}:{r['line_number']}: {r['issue_text']}")
        lines.append("")

    for name in ("backend", "web"):
        semgrep = load(out / f"semgrep-{name}.json")
        if semgrep is None:
            continue
        results = semgrep.get("results", [])
        counts = Counter(r["extra"].get("severity", "INFO") for r in results)
        lines += [f"## Semgrep ({name}): {len(results)} finding(s) "
                  f"(error {counts['ERROR']}, warning {counts['WARNING']}, info {counts['INFO']})", ""]
        for r in results:
            if r["extra"].get("severity") in ("ERROR", "WARNING"):
                lines.append(f"- {r['extra']['severity']} {r['check_id'].split('.')[-1]} "
                             f"{r['path'].replace('/src/', '')}:{r['start']['line']}")
        lines.append("")

    pip_audit = load(out / "pip-audit.json")
    if pip_audit is not None:
        deps = pip_audit.get("dependencies", pip_audit if isinstance(pip_audit, list) else [])
        vulnerable = [d for d in deps if d.get("vulns")]
        lines += [f"## pip-audit (Python dependencies): {len(deps)} package(s), {len(vulnerable)} with known "
                  f"vulnerabilities", ""]
        for d in vulnerable:
            ids = sorted({v["id"] for v in d["vulns"]})
            fixed = sorted({f for v in d["vulns"] for f in (v.get("fix_versions") or [])})
            lines.append(f"- {d['name']} {d['version']}: {len(ids)} advisories ({', '.join(ids)}); fixed in: "
                         f"{', '.join(fixed) or 'no fix yet'}")
        lines.append("")

    npm = load(out / "npm-audit.json")
    if npm is not None:
        meta = npm.get("metadata", {}).get("vulnerabilities", {})
        lines += [f"## npm audit (console, production dependencies): "
                  f"critical {meta.get('critical', 0)}, high {meta.get('high', 0)}, "
                  f"moderate {meta.get('moderate', 0)}, low {meta.get('low', 0)}", ""]
        for name, v in sorted(npm.get("vulnerabilities", {}).items()):
            if v.get("severity") in ("critical", "high", "moderate"):
                fix = v.get("fixAvailable")
                fix_text = "fix available" if fix else "no fix available"
                lines.append(f"- {v['severity']} {name} ({v.get('range', '')}): {fix_text}")
        lines.append("")

    for grype in sorted(out.glob("grype-*.json")):
        data = load(grype)
        if data is None:
            continue
        matches = data.get("matches", [])
        counts = Counter(m["vulnerability"]["severity"] for m in matches)
        lines += [f"## Grype {grype.stem.replace('grype-', '')}: {len(matches)} match(es) "
                  f"(critical {counts['Critical']}, high {counts['High']}, medium {counts['Medium']}, "
                  f"low {counts['Low']}, negligible {counts['Negligible']}, unknown {counts['Unknown']})", ""]
        for m in matches:
            if m["vulnerability"]["severity"] in ("Critical", "High"):
                art = m["artifact"]
                fix = ", ".join(m["vulnerability"].get("fix", {}).get("versions", [])) or "no fix yet"
                lines.append(f"- {m['vulnerability']['severity']} {m['vulnerability']['id']} "
                             f"{art['name']} {art['version']} ({art.get('type', '')}; fixed in {fix})")
        lines.append("")

    gitleaks = load(out / "gitleaks.json")
    if gitleaks is not None:
        lines += [f"## Gitleaks (the shipped bundle): {len(gitleaks)} finding(s)", ""]
        for g in gitleaks:
            lines.append(f"- {g.get('RuleID')} {g.get('File', '').replace('/scan/', '')}:{g.get('StartLine')}")
        lines.append("")

    for name, title in (("zap-baseline", "OWASP ZAP baseline"), ("zap-api", "OWASP ZAP API scan")):
        zap = load(out / f"{name}.json")
        if zap is None:
            continue
        # Alerts about the platform only: the scanner's own browser also contacts other sites (update checks)
        sites = [site for site in zap.get("site", []) if site.get("alerts")]
        alerts = [a for site in sites for a in site["alerts"]]
        counts = Counter(a.get("riskdesc", "").split(" ")[0] for a in alerts)
        lines += [f"## {title} ({zap.get('@version', '?')}): {len(alerts)} alert type(s) "
                  f"(high {counts['High']}, medium {counts['Medium']}, low {counts['Low']}, "
                  f"informational {counts['Informational']})", ""]
        for site in sites:
            for a in site["alerts"]:
                lines.append(f"- {a.get('riskdesc')}: {a.get('name')} ({a.get('count', '?')} instance(s); "
                             f"{site.get('@name')})")
        lines.append("")

    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1])
