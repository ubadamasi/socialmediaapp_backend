#!/usr/bin/env python3
"""
Build the DSGF compliance pack (runs inside the tooling container; compliance/build.sh starts it).

Every compliance/docs/*.md with front matter like

    ---
    ref: B-03
    title: Security Design and Threat Model
    version: "1.0"
    date: 2026-11-22
    status: Draft for Desk Officer review
    classification: Restricted
    ---

becomes dist/NITDA-ITD-DSGF-ENG-NSMTAP-2026_<ref>_v<version>.docx and .pdf (the checklist's naming rule: engagement
reference, item Ref, version), with a document-control table after the title. Diagrams (diagrams/*.dot) are rendered
first, so documents can include diagrams/out/<name>.png. Notices to the Desk Officer (compliance/notices/*.md, such as
N-01) have the same front matter and are built the same way, with their own ref; INDEX.md lists the documents only.

    python3 build.py [--only REF ...] [--no-pdf]        (REF: a document's or a notice's ref, e.g. B-03 or N-01)
"""
import argparse
import datetime as dt
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOCS, DIAGRAMS, TEMPLATES, DIST = ROOT / "docs", ROOT / "diagrams", ROOT / "templates", ROOT / "dist"
NOTICES = ROOT / "notices"
ENGAGEMENT = "NITDA/ITD/DSGF-ENG/NSMTAP/2026"
FILE_PREFIX = "NITDA-ITD-DSGF-ENG-NSMTAP-2026"
CONTRACTOR = "BeeSoft (Contractor); Project Manager: Ahmad Abbati Bako, +2347031015096, ahmadabbati@beesoft.com.ng"
RECIPIENT = "Dr. Adamu Sani, NITDA Desk Officer, Information Technology Department"
REQUIRED = ("ref", "title", "version", "date", "status")


def run(cmd, **kwargs):
    result = subprocess.run(cmd, capture_output=True, text=True, **kwargs)
    if result.returncode != 0:
        sys.exit(f"failed: {' '.join(map(str, cmd))}\n{result.stdout}\n{result.stderr}")
    return result


def render_diagrams():
    out = DIAGRAMS / "out"
    out.mkdir(exist_ok=True)
    for source in sorted(DIAGRAMS.glob("*.dot")):
        target = out / f"{source.stem}.png"
        # Liberation Sans unless the file says otherwise (Graphviz's own default is a serif font)
        font = "Liberation Sans"
        run(["dot", "-Tpng", "-Gdpi=200", f"-Gfontname={font}", f"-Nfontname={font}", f"-Efontname={font}",
             "-Efontsize=9", "-o", str(target), str(source)])
        print(f"  diagram {target.name}")


def reference_docx():
    target = TEMPLATES / "reference.docx"
    if not target.exists():
        default = Path(tempfile.mkdtemp()) / "default.docx"
        default.write_bytes(subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"],
                                           capture_output=True, check=True).stdout)
        run(["python3", str(ROOT / "tools" / "make_reference_docx.py"), str(default), str(target)])
        print("  template reference.docx")
    return target


def split_front_matter(text, path):
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not match:
        sys.exit(f"{path.name}: no front matter")
    meta = yaml.safe_load(match.group(1)) or {}
    missing = [k for k in REQUIRED if not meta.get(k)]
    if missing:
        sys.exit(f"{path.name}: front matter lacks {', '.join(missing)}")
    return meta, match.group(2)


def long_date(value):
    if isinstance(value, (dt.date, dt.datetime)):
        return value.strftime("%-d %B %Y")
    return str(value)


def control_block(meta):
    rows = [
        ("Engagement reference", ENGAGEMENT),
        # A notice (N-01, ...) is not a checklist item: its row says so.
        ("Notice" if str(meta["ref"]).startswith("N-") else "Checklist item",
         f"{meta['ref']}" + (f" ({meta['item']})" if meta.get("item") else "")),
        ("Document", meta["title"]),
        ("Version", str(meta["version"])),
        ("Date", long_date(meta["date"])),
        ("Status", meta["status"]),
        ("Classification", meta.get("classification", "Internal: NITDA and Contractor")),
        ("Prepared by", meta.get("prepared_by", CONTRACTOR)),
        ("Submitted to", meta.get("submitted_to", RECIPIENT)),
    ]
    lines = ["| Document control | |", "|:---|:---|"]
    lines += [f"| {k} | {v} |" for k, v in rows]
    history = meta.get("history") or [{"version": meta["version"], "date": meta["date"], "change": "First issue"}]
    lines += ["", "| Version | Date | Change |", "|:---|:---|:---|"]
    lines += [f"| {h['version']} | {long_date(h['date'])} | {h['change']} |" for h in history]
    return "\n".join(lines)


def build(path, reference, make_pdf):
    meta, body = split_front_matter(path.read_text(), path)
    name = f"{FILE_PREFIX}_{meta['ref']}_v{meta['version']}"
    title_meta = {"title": meta["title"], "subtitle": meta.get("subtitle", "NITDA Social Media Trends Analytics "
                                                                            "Platform (AI), Phase II")}
    document = (f"---\n{yaml.safe_dump(title_meta, allow_unicode=True)}---\n\n{control_block(meta)}\n\n"
                f"\\newpage\n\n{body}")
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "doc.md"
        source.write_text(document)
        docx = DIST / f"{name}.docx"
        result = run(["pandoc", str(source), "--from", "markdown+pipe_tables+grid_tables+yaml_metadata_block",
             "--to", "docx", "--reference-doc", str(reference), "--lua-filter", str(TEMPLATES / "pagebreak.lua"), "--lua-filter", str(TEMPLATES / "table-widths.lua"),
             "--resource-path", f"{DOCS}:{DIAGRAMS / 'out'}:{ROOT / 'evidence' / 'screenshots'}:{ROOT}",
             "-o", str(docx)])
        for line in (result.stderr or "").splitlines():   # e.g. an image that could not be found
            print(f"    pandoc: {line}")
        if make_pdf:
            # Its own profile in the temporary folder: LibreOffice cannot start without a writable one.
            run(["soffice", f"-env:UserInstallation=file://{tmp}/lo-profile", "--headless", "--norestore",
                 "--convert-to", "pdf", "--outdir", str(DIST), str(docx)],
                env={"HOME": tmp, "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"})
    print(f"  {name}.docx" + (" + .pdf" if make_pdf else ""))
    return meta, name


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", default=None, help="Item or notice refs to build (e.g. B-03 A-09 N-01)")
    parser.add_argument("--no-pdf", action="store_true")
    args = parser.parse_args()
    DIST.mkdir(exist_ok=True)
    print("Diagrams")
    render_diagrams()
    print("Documents")
    reference = reference_docx()
    built, notices = [], []
    for folder, done in ((DOCS, built), (NOTICES, notices)):
        for path in sorted(folder.glob("*.md")):
            meta, _ = split_front_matter(path.read_text(), path)
            if args.only and meta["ref"] not in args.only:
                continue
            done.append(build(path, reference, not args.no_pdf))
    index = ["Ref | Title | Version | Status | Files", "--- | --- | --- | --- | ---"]
    index += [f"{m['ref']} | {m['title']} | {m['version']} | {m['status']} | {n}.docx, {n}.pdf" for m, n in built]
    if not args.only:
        (DIST / "INDEX.md").write_text("\n".join(index) + "\n")
    print(f"{len(built)} document(s)" + (f" and {len(notices)} notice(s)" if notices else "") + f" in {DIST}")


if __name__ == "__main__":
    main()
