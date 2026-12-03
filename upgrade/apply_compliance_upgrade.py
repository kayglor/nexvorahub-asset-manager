#!/usr/bin/env python3
"""Compliance-profile and continual-improvement upgrade for the NexvoraHub Asset Manager.

Applies the regional asset-management compliance template (sections A to H) and a
continual-improvement log to the asset engine (the aa* functions).

Usage:
    python3 apply_compliance_upgrade.py index.html            # the built single-file app (recomputes the CSP hash)
    python3 apply_compliance_upgrade.py ../live/app/src/app.html   # the Studio source the engine is extracted from
    python3 apply_compliance_upgrade.py shell.html                 # this app's interface: state-restore fix only
Then run build.py as usual (it regenerates the script hashes).

Every change is anchored on exact text. The script stops without writing if any anchor is
missing or appears more than once, and does nothing if the upgrade is already applied.
"""
import base64, hashlib, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
ADDON = (HERE / 'compliance_addon.js').read_text(encoding='utf-8')

CTL_OLD = "function aaCompCtl(C) { return `<details class=\"mtr-in aa-np\"><summary><b>Standards and compliance</b> – jurisdictions, applicability decisions, sourced design lives</summary>${aaCompHtml(C, true)}</details>`; }"
CTL_NEW = "function aaCompCtl(C) { return `<details class=\"mtr-in aa-np\"><summary><b>Standards and compliance</b> – site and jurisdiction profile, obligations register, crosswalk, assurance, source log and continual improvement</summary>${aaCompHtml(C, true)}</details>`; }\n" + ADDON.rstrip() + "\n"

EDITS = [
    # D: the remaining register fields, and a next-review date that has passed reopens the obligation
    ("stale = eff !== 'unc' && (!isFinite(ver) || (now - ver) / 2.63e9 > cadence);",
     "stale = eff !== 'unc' && (!isFinite(ver) || (now - ver) / 2.63e9 > cadence || (isFinite(Date.parse(u.next)) && Date.parse(u.next) < now));"),
    ("noOwn: eff === 'yes' && !String(u.owner || '').trim() }); };",
     "noOwn: eff === 'yes' && !String(u.owner || '').trim(), auth: u.auth || '', freq: u.freq || '', rev: u.rev || '', next: u.next || '', vers: u.vers || '', gap: u.gap || '', pri: u.pri || '', due: u.due || '', acst: u.acst || '', late: !!(String(u.gap || '').trim() && u.acst !== 'done' && isFinite(Date.parse(u.due)) && Date.parse(u.due) < now) }); };"),
    # aaComp gains sites, localisation, asset profiles, crosswalk, findings, index, assurance and source log
    ("return { jur, ob, rd, as, c, gaps:", "return aaCompX(C, { jur, ob, rd, as, c, gaps:"),
    ("jDone: jur.filter(j => j.done).length };\n}\nconst aaStLabel", "jDone: jur.filter(j => j.done).length });\n}\nconst aaStLabel"),
    # the Standards panel follows the template order
    ("return `<h3>Standards and compliance</h3><p class=\"note\">${esc(AA_COMP_NOTE)}</p><div class=\"kpis\">",
     "return `<h3>Standards and compliance</h3><p class=\"note\">${esc(AA_COMP_NOTE)}</p>${edit ? '<p class=\"row aa-np\"><button class=\"btn primary\" data-act=\"dl-aa-docx\">Compliance profile (Word)</button><button class=\"btn\" data-act=\"dl-aa-xlsx\">Excel workbook</button><span class=\"note\">The Word profile follows the regional template, sections A to H, with the improvement log.</span></p>' : ''}<div class=\"kpis\">"),
    ("['Data readiness', K.rd.avg == null ? '–' : pct(K.rd.avg, 0), `${f0(K.rd.nGap)} fields not in the register`]].map(",
     "['Data readiness', K.rd.avg == null ? '–' : pct(K.rd.avg, 0), `${f0(K.rd.nGap)} fields not in the register`], ['Assurance index', K.idx.v == null ? '–' : pct(K.idx.v, 0), 'completeness and currency'], ['Improvement findings', f0(K.ci.open), `${f0(K.ci.overdue)} overdue`]].map("),
    ("\n  <h4>Jurisdiction profile</h4>", "\n  ${aaSecA(C, K, edit)}<h4>B · Jurisdiction profile</h4>"),
    ("<tbody>${jr}</tbody></table></div>\n  <h4>Applicability register</h4>",
     "<tbody>${jr}</tbody></table></div>${aaSecB(C, K, edit)}${aaSecC(C, K, edit)}\n  <h4>D · Compliance obligations register</h4>"),
    ("<tbody>${ot}</tbody></table></div>\n  ${cu}<h4>ISO 55001 self-assessment</h4>",
     "<tbody>${ot}</tbody></table></div>${aaSecD(C, K, edit)}\n  ${cu}${aaSecE(C, K, edit)}<h4>ISO 55001 self-assessment</h4>"),
    ("<tbody>${isT}</tbody></table></div>\n  <h4>Where the analysis assumed a figure</h4>",
     "<tbody>${isT}</tbody></table></div>${aaSecG(C, K, edit)}${aaSecH(C, K, edit)}${aaSecI(C, K, edit)}\n  <h4>Where the analysis assumed a figure</h4>"),
    (CTL_OLD, CTL_NEW),
    # Excel: the register carries every template field, and the new sections get their own sheets
    ("'Last verified', 'Review due', 'Official source'].map(t => B(1, t)), ...K.ob.map(o => [o.id, o.src, o.type, o.scope, o.jur, o.trig, o.n || '', dl(o.eff), o.why, o.ctrl, o.ev, o.owner, o.ver, o.stale ? 'yes' : '', o.url])]",
     "'Last verified', 'Review due', 'Official source', 'Responsible authority', 'Frequency, threshold or deadline (source)', 'Source version', 'Reviewer', 'Next review or change trigger', 'Gap and action', 'Priority', 'Action due', 'Action status', 'Action overdue'].map(t => B(1, t)), ...K.ob.map(o => [o.id, o.src, o.type, o.scope, o.jur, o.trig, o.n || '', dl(o.eff), o.why, o.ctrl, o.ev, o.owner, o.ver, o.stale ? 'yes' : '', o.url, o.auth, o.freq, o.vers, o.rev, o.next, o.gap, o.pri, o.due, aaLbl(AA_ACST, o.acst), o.late ? 'yes' : ''])]"),
    ("fs.map(f => [g, f[0], f[1] == null ? 'not in the register' : B(3, f[1])]))] }); }",
     "fs.map(f => [g, f[0], f[1] == null ? 'not in the register' : B(3, f[1])]))] }, ...aaCompSheets(C, K, B)); }"),
    # PowerPoint: the compliance slide states the assurance index and the improvement position
    ("`Minimum asset record ${pct(K.rd.avg, 0)} complete; ${f0(K.rd.nGap)} fields not in the register` : null, 'A planning aid, not a legal register: local review confirms each obligation']",
     "`Minimum asset record ${pct(K.rd.avg, 0)} complete; ${f0(K.rd.nGap)} fields not in the register` : null, K.idx.v != null ? `Compliance assurance index ${pct(K.idx.v, 0)}; ${f0(K.ci.open)} improvement findings open, ${f0(K.ci.overdue)} overdue` : null, 'A planning aid, not a legal register: local review confirms each obligation']"),
    # Advice: overdue improvement actions come first
    ("if (K.rd.nGap) items.push({ h: 1, horizon: AA_HOR[1], type: 'Data', title: 'Add the missing asset-record fields'",
     "if (K.ci.overdue) items.push({ h: 0, horizon: AA_HOR[0], type: 'Compliance', title: `Close ${f0(K.ci.overdue)} overdue improvement action${K.ci.overdue === 1 ? '' : 's'}`, why: `${f0(K.ci.overdue)} of ${f0(K.ci.open)} open findings in the continual-improvement log are past their due date.`, value: null, n: K.ci.overdue, act: 'Review each with its owner, confirm the root cause, complete the corrective action and record how its effectiveness was checked.' }); if (K.rd.nGap) items.push({ h: 1, horizon: AA_HOR[1], type: 'Data', title: 'Add the missing asset-record fields'"),
    # Actions: the Word profile and the improvement buttons
    ("if (act === 'dl-aa-pdf') {",
     "if (act === 'dl-aa-docx') { try { save(base + '-compliance-profile.docx', aaDocx(C), 'Word compliance profile'); } catch (e) { toast('Word: ' + (e && e.message ? e.message : 'could not be built')); } return true; }\n    if (act === 'dl-aa-pdf') {"),
    ("if (act === 'aa-del') {", "if (aaCiAct(act, b)) return true;\n  if (act === 'aa-del') {"),
]

# Shell fix (index.html / shell.html only): state saved under acomp, cmp and arep was written to the
# browser but never read back, because only keys declared in the initial state are restored.
OPTIONAL = [
    ("adocs: [], adata: null, adir: null, afc: null, assetCfg: {}, energy: { currency: '' } };",
     "adocs: [], adata: null, adir: null, afc: null, assetCfg: {}, energy: { currency: '' }, acomp: {}, cmp: null, arep: null };"),
]


def main(path):
    p = pathlib.Path(path)
    s = p.read_text(encoding='utf-8')
    if 'function aaCompHtml(' not in s:  # shell.html: only the state-restore fix applies
        for old, new in OPTIONAL:
            if s.count(old) == 1:
                p.write_text(s.replace(old, new, 1), encoding='utf-8')
                print(f'{p}: state restore fixed (acomp, cmp, arep now reload with the page)')
                return 0
        print(f'{p}: no asset engine and no state line found, nothing to do')
        return 0
    if 'function aaCompX(' in s:
        print(f'{p}: upgrade already applied, nothing to do')
        return 0
    bad = [(i, s.count(old)) for i, (old, _) in enumerate(EDITS) if s.count(old) != 1]
    if bad:
        for i, n in bad:
            print(f'{p}: anchor {i} found {n} times: {EDITS[i][0][:90]!r}')
        print('Nothing written.')
        return 1
    for old, new in EDITS:
        s = s.replace(old, new, 1)
    for old, new in OPTIONAL:
        if s.count(old) == 1:
            s = s.replace(old, new, 1)
            print(f'{p}: state restore fixed (acomp, cmp, arep now reload with the page)')
    # Built single-file app: the inline script is allowed by its SHA-256 hash, so recompute it
    m = re.search(r"<meta http-equiv=\"Content-Security-Policy\" content=\"[^\"]*script-src '(sha256-[^']+)'", s)
    if m:
        scripts = [x.group(1) for x in re.finditer(r'<script>(.*?)</script>', s, re.S)]
        new = 'sha256-' + base64.b64encode(hashlib.sha256(scripts[0].encode('utf-8')).digest()).decode()
        s = s.replace(m.group(1), new)
        hdr = p.parent / '_headers'
        if hdr.exists():
            h = hdr.read_text(encoding='utf-8')
            if m.group(1) in h:
                hdr.write_text(h.replace(m.group(1), new), encoding='utf-8')
                print(f'{hdr}: script hash updated')
        print(f'{p}: Content-Security-Policy script hash updated to {new}')
    p.write_text(s, encoding='utf-8')
    print(f'{p}: {len(EDITS)} changes applied')
    return 0


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
