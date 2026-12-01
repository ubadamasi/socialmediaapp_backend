#!/usr/bin/env python3
"""
Summarise a release's CycloneDX SBOMs (one per image) and, if given, the Grype scans of them, as Markdown for the SBOM
report (checklist C-04, D-09): components by type, licences (with copyleft ones listed), and vulnerabilities by
severity, with every critical and high one named.

    python3 sbom_summary.py <sbom-dir> [<grype-dir>]
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

COPYLEFT = ("GPL", "AGPL", "LGPL", "MPL", "EPL", "CDDL", "EUPL", "OSL", "SSPL")


def licences_of(component):
    found = []
    for entry in component.get("licenses") or []:
        if "license" in entry:
            lic = entry["license"]
            found.append(lic.get("id") or lic.get("name") or "unknown")
        elif "expression" in entry:
            found.append(entry["expression"])
    return found or ["(not declared)"]


def main(sbom_dir, grype_dir=None):
    lines = []
    totals = Counter()
    copyleft = defaultdict(set)
    licence_totals = Counter()
    for sbom_path in sorted(Path(sbom_dir).glob("*.cdx.json")):
        image = sbom_path.name.replace(".cdx.json", "")
        data = json.loads(sbom_path.read_text())
        # Packages only: Syft also lists the image's files as components of type "file" (kept in the SBOM file itself)
        everything = data.get("components", [])
        components = [c for c in everything if c.get("type") != "file"]
        files = len(everything) - len(components)
        ecosystems = Counter()
        for c in components:
            purl = c.get("purl", "")
            ecosystems[purl.split(":")[1].split("/")[0] if purl.startswith("pkg:") else "other"] += 1
            for lic in licences_of(c):
                licence_totals[lic] += 1
                if any(tag in lic.upper() for tag in COPYLEFT):
                    copyleft[lic].add(f"{c.get('name')} ({image})")
        totals[image] = len(components)
        spec = data.get("specVersion", "?")
        lines.append(f"| {image} | {len(components)} | "
                     + ", ".join(f"{k} {v}" for k, v in ecosystems.most_common(6)) + f" | {files} | CycloneDX {spec} |")
    out = ["| Image | Packages | By ecosystem (package URL type) | Files also listed | Format |", "|---|---|---|---|---|",
           *lines, "", f"Total packages across images: {sum(totals.values())} (shared base layers counted once per image).",
           "",
           "| Licence (top 15) | Components |", "|---|---|"]
    out += [f"| {lic} | {n} |" for lic, n in licence_totals.most_common(15)]
    out += ["", "Copyleft licences found (name: components):", ""]
    if copyleft:
        for lic, comps in sorted(copyleft.items()):
            shown = sorted(comps)
            out.append(f"- {lic}: {len(shown)} ({', '.join(shown[:8])}{', ...' if len(shown) > 8 else ''})")
    else:
        out.append("- none")
    if grype_dir:
        out += ["", "| Image | Critical | High | Medium | Low | Negligible | Unknown | With a fix |",
                "|---|---|---|---|---|---|---|---|"]
        severe = []
        for gpath in sorted(Path(grype_dir).glob("grype-*.json")):
            try:
                g = json.loads(gpath.read_text())
            except ValueError:
                out.append(f"| {gpath.stem.replace('grype-', '')} | scan missing | | | | | | |")
                continue
            matches = g.get("matches", [])
            sev = Counter(m["vulnerability"]["severity"] for m in matches)
            fixable = sum(1 for m in matches if m["vulnerability"].get("fix", {}).get("versions"))
            out.append(f"| {gpath.stem.replace('grype-', '')} | {sev['Critical']} | {sev['High']} | {sev['Medium']} | "
                       f"{sev['Low']} | {sev['Negligible']} | {sev['Unknown']} | {fixable} |")
            for m in matches:
                if m["vulnerability"]["severity"] in ("Critical", "High"):
                    art = m["artifact"]
                    fix = ", ".join(m["vulnerability"].get("fix", {}).get("versions", [])) or "no fix yet"
                    severe.append(f"- {gpath.stem.replace('grype-', '')}: {m['vulnerability']['severity']} "
                                  f"{m['vulnerability']['id']} in {art['name']} {art['version']} ({art.get('type', '')}); "
                                  f"fixed in: {fix}")
        out += ["", "Critical and high findings:", ""] + (sorted(set(severe)) or ["- none"])
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
