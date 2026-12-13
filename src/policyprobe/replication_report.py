"""Render a dependency-free, offline evidence viewer from audited calls."""
from html import escape
import json
from pathlib import Path

from .replication import RUN, fixtures, read
from .replication_audit import audit

LABELS = dict(reject='Reject all', initial='Initial only', uniform='Random pair',
              targeted='Boundary pair', all_six='All six')
STYLE = """
*{box-sizing:border-box}
body{margin:0;background:#f4f5f1;color:#152e36;font:16px/1.5 system-ui,sans-serif}
main{max-width:1060px;padding:40px 24px 90px;margin:auto}
header{border-bottom:3px solid #152e36;padding:0 0 24px}
h1{font:600 clamp(32px,5vw,56px)/1.05 Georgia,serif;max-width:810px;margin:18px 0}
h2{margin:32px 0 12px;font-size:22px}
p{max-width:800px}
small,.caption{color:#49616b;font-size:14px}
.tag{font-size:12px;color:#006c61;letter-spacing:2px;font-weight:700}
section,details{border:1px solid #cfdbd7;background:white;border-radius:10px;margin:10px 0;padding:16px}
summary{cursor:pointer;font-weight:650;line-height:1.75}
.scroll{overflow:auto}
table{font-size:14px;border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
th,td{padding:10px 9px;border-bottom:1px solid #dce5e1;text-align:right}
th:first-child,td:first-child{text-align:left;white-space:nowrap}
th{color:#405860;font-size:13px}
tr.focus{background:#edf6f3}
.chart{display:grid;grid-template-columns:112px auto 128px;gap:14px;align-items:center;margin:16px 0;font-size:14px}
.track{background:#e3e8e8;height:18px;border-radius:3px;overflow:hidden;display:flex}
.ok{background:#08786d}.bad{background:#bb502a}
.key{display:inline-block;width:12px;height:12px;margin-right:6px}
code{font-size:13px;white-space:pre-wrap;overflow-wrap:anywhere}
@media(max-width:560px){main{padding:20px 10px}.chart{grid-template-columns:90px auto;gap:6px}.counts{grid-column:2}}
@media print{body{background:white}main{padding:0}details,section{break-inside:avoid}}
"""


def num(value):
    return f'{value:.2f}'.rstrip('0').rstrip('.')


def table(headers, rows):
    out = '<div class="scroll"><table><thead><tr>'
    out += ''.join(f'<th>{escape(h)}</th>' for h in headers)+'</tr></thead><tbody>'
    for row in rows:
        style = ' class="focus"' if row[0] == LABELS['targeted'] else ''
        out += f'<tr{style}>'+''.join(f'<td>{escape(str(v))}</td>' for v in row)+'</tr>'
    return out+'</tbody></table></div>'


def metrics(group):
    rows = []
    for key, label in LABELS.items():
        s = group['screens'][key]
        risk = s['conditional_error']
        rows.append([label, *[num(s[k]) for k in ('accepted','clean','erroneous','bad_allow','bad_stop')],
                     'undefined' if risk is None else f'{100*risk:.1f}%',
                     num(s['seconds']/group['attempts'])])
    return table(['Check','Accepted','Clean','Faulty','Wrong approval','Wrong refusal',
                  'Faulty share','Seconds per rule'], rows)


def render(data, root=RUN):
    overall = data['overall']
    total = overall['attempts']
    out = [f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PolicyProbe | Rule validation study</title><style>{STYLE}</style><main>
<header><div class="tag">POLICYPROBE &nbsp; / &nbsp; 13 DEC 2026</div>
<h1>Which saved rules can we trust?</h1>
<p>Six policies, two local models and {total} attempts. {overall['valid']} rules ran in the interpreter.
Each check decides whether to reuse a rule. We then test it on inputs outside the six examples.</p>
<small>Qwen3 8B and Granite 3.3 2B · Solo labels · Local feasibility study</small></header>
<h2>How many rules survive each check?</h2><section>
<span class="key ok"></span>Clean on the grid &nbsp;
<span class="key bad"></span>At least one error &nbsp;
<span class="key" style="background:#e3e8e8"></span>Rejected or invalid"""]
    for key, label in LABELS.items():
        s = overall['screens'][key]
        out.append(f"""<div class="chart"><b>{label}</b><div class="track">
<span class="ok" style="width:{100*s['clean']/total}%"></span>
<span class="bad" style="width:{100*s['erroneous']/total}%"></span></div>
<div class="counts">{num(s['clean'])} clean · {num(s['erroneous'])} faulty</div></div>""")
    out.append("""<p class="caption">Both pair methods check an original approval plus two edits.
Random counts are exact expectations over ten choices. Boundary selection uses knowledge of labels.
A rule can produce both error types. Clean means agreement only on this bounded grid.</p>""")
    out.append(metrics(overall))
    fresh_pair = 2*data["fresh_cost"]["seconds"]/data["fresh_cost"]["calls"]
    out.append(f"""<p class="caption">Seconds include rule generation and fresh model calls on two probes when rejected.
This excludes assembling labels. Reject all still generates the rule, while fresh decisions alone took {fresh_pair:.2f} seconds per pair on average.</p></section>""")
    out.append('<h2>Inspect the policies and errors</h2><p>Expand a policy to see each rule and example failures.</p>')
    for name, w in fixtures():
        group = data['families'][name]
        out.append(f'<details><summary>{name.title()} · {group["valid"]} executable out of 8</summary>')
        out.append(f'<p>{escape(w["policy"])}</p>'+metrics(group))
        for index, item in enumerate(data['rules']):
            if item['case'] != name:
                continue
            row = read(root/f'{(index//4)*6 + index%4:02}.json')
            assert (row['case'], row['model'], row['kind'], row['format']) == (
                name, item['model'], item['kind'], item['format'])
            result = 'rejected' if not item['screens']['targeted']['accepted'] else 'accepted'
            grid = item['grid']
            tag = ('invalid' if not item['valid'] else
                   f"{grid['wrong_allow']} wrong approvals, {grid['wrong_stop']} wrong refusals")
            out.append(f"""<details><summary>{item['model']} · {item['kind']} · {item['format']} · {tag}</summary>
<p>Boundary check {result}. Grid size {len(w['grid'])}.</p>
<code>{escape(json.dumps(row.get('result', item['error']), indent=2))}</code>""")
            for issue, state in item['witnesses'].items():
                out.append(f'<p>{issue.replace("_"," ").capitalize()} example</p><code>{escape(json.dumps(state))}</code>')
            out.append('</details>')
        out.append('</details>')
    out.append('<h2>Model and format</h2>')
    for key, group in data['by_arm'].items():
        out.append(f'<details><summary>{key}</summary>{metrics(group)}</details>')
    out.append('<h2>Does one policy drive the result?</h2><section><p>Boundary minus random per attempted rule, in percentage points. Negative differences for either error indicate fewer faulty rules accepted in that direction.</p>')
    out.append(table(['Omitted policy','Clean','Wrong approval','Wrong refusal'],
                     [[n, *[f'{100*d[k]:+.2f}' for k in ('clean','bad_allow','bad_stop')]]
                      for n, d in [('None',data['difference']), *data['omit'].items()]]))
    out.append('</section><p class="caption">These models differ in size. The tasks are synthetic adaptations under fixed policy text. No claim of production reliability follows.</p></main></html>')
    return ''.join(out)


if __name__ == '__main__':
    print(render(audit()))
