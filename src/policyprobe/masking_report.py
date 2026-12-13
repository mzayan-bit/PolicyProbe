"""Offline viewer for the controlled test, generated only from replayed evidence."""
from html import escape
import json

from .masking import RUN, fixtures, read
from .masking_audit import audit
from .replication_report import STYLE, table, num


def truth(result, labels):
    cells = []
    for mask, (answer, label) in enumerate(zip(result, labels, strict=True)):
        css = 'missing' if answer is None else ('right' if answer is label else 'wrong')
        value = '?' if answer is None else ('Y' if answer else 'N')
        cells.append(f'<td class="{css}">{value}</td>')
    return ''.join(cells)


def render(data, root=RUN):
    metrics = data['overall']
    out = [f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PolicyProbe | When reasons overlap</title><style>{STYLE}
.right{{background:#dff3eb}}.wrong{{background:#ffe0d6;font-weight:bold}}.missing{{background:#eee}}
.truth td,.truth th{{text-align:center;min-width:48px}}
.truth td:first-child,.truth th:first-child{{text-align:left}}
</style><main><header><div class="tag">POLICYPROBE &nbsp; / &nbsp; CONTROLLED STUDY</div>
<h1>Can two reasons hide a faulty rule?</h1>
<p>For each policy, start with a decision. Change one condition at a time or two at once.
Either way, the correct decision reverses. Which test catches rules that fail on new inputs?</p>
<small>Six synthetic policies · 24 generated rules · 96 fresh calls · 13 December 2026</small></header>
<h2>Rules retained after validation</h2><section>
<p>Of the 24 generated rules, {metrics['invalid']} could not run. Each test checks values near the cutoffs.
A clean rule also passed all eight checks farther from the cutoffs.</p>"""]
    labels = [('anchor','Starting case'),('isolated','Three single changes'),('overlap','Three double changes'),
              ('random','Three random changes'),('full','All eight cases')]
    rows = []
    for key, label in labels:
        s = metrics['screens'][key]
        rows.append([label]+[num(s[k]) for k in ('accepted','clean','faulty','wrong_allow','wrong_stop')])
    out.append(table(['Validation','Retained','Clean','Faulty','Wrong approval','Wrong refusal'],rows))
    out.append("""<p class="caption">All methods include the starting case. Random results average over 35 possible
choices. One rule can make both kinds of errors. Deliberate mutations are excluded.</p></section>
<h2>Inspect decisions</h2><p>Each bit tracks one field in the order shown.
A 1 marks a failed requirement or a qualifying route. Y means approve, N means deny and ? means unknown.
Red cells disagree with the reference. Expand a policy to inspect the inputs and model outputs.</p>""")
    for name, w in fixtures():
        out.append(f'<details><summary>{name.title()} · {escape(w["action"])}</summary><p>{escape(w["policy"])}</p>')
        out.append('<p>Bit order from left to right — '+escape(', '.join(w['initial']))+'</p>')
        out.append(table(['Mask','Conditions changed','Near values','Distant values','Reference'],
                         [[f'{i:03b}',str(i.bit_count()),str(list(w['near'][i].values())),
                           str(list(w['far'][i].values())),'Y' if w['labels'][i] else 'N'] for i in range(8)]))
        out.append('<div class="scroll"><table class="truth"><tr><th>Decisions</th>'+
                   ''.join(f'<th>{i:03b}</th>' for i in range(8))+'</tr>')
        for r in data['fresh']:
            if r['case']==name:
                out.append(f'<tr><td>{r["model"]} · fresh</td>'+truth(r['predictions'],w['labels'])+'</tr>')
        for r in data['rules']:
            if r['case']==name:
                for split in ['near','far']:
                    label = f'{r["model"]} · {r["kind"]} · {split}'
                    out.append(f'<tr><td>{label}</td>'+truth(r[split],w['labels'])+'</tr>')
        out.append('</table></div></details>')
    out.append('<h2>Saved expressions</h2>')
    for i in range(120):
        if i%10 not in (0,1):
            continue
        r = read(root/f'{i:03}.json')
        value = escape(json.dumps(r.get('result',r.get('error')), indent=2))
        out.append(f'<details><summary>{r["case"]} · {r["model"]} · {r["kind"]}</summary><code>{value}</code></details>')
    out.append('<p class="caption">One generation per condition. These controlled combinations do not estimate real-world incidence.</p></main></html>')
    return ''.join(out)


if __name__ == '__main__':
    print(render(audit()))
