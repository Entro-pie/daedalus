"""Static HTML with local fragment links. Only validated inventories enter the view."""
from html import escape

from .analysis import cycles
from .model import sanitize, validate

HEADER = """<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Daedalus · Dependency map</title>
<style>
*{box-sizing:border-box}
body{margin:0 auto;padding:4vw;max-width:1180px;background:#101922;color:#eaf3fa;
font:16px/1.5 system-ui,sans-serif}
small,summary{color:#9edfd4;letter-spacing:.08em}
h1{font-size:clamp(26px,4vw,48px);margin:.3em 0;line-height:1.12}
p,span{color:#bbcad9}
article,nav{display:grid;grid-template-columns:1.1fr 1fr 1fr;gap:16px;padding:18px}
article{background:#1b2a39;border-left:4px solid #547893;border-radius:8px;
margin-bottom:8px;overflow-wrap:anywhere;scroll-margin:20vh}
article:target,a:focus-visible{outline:3px solid #ffcc80}
a{color:#8ce5d2;text-underline-offset:4px}
span,strong{display:block;font-size:.85rem}
strong{color:#ffcb86}
summary{cursor:pointer}
details{margin:20px 0}
@media(max-width:640px){article{grid-template-columns:1fr}nav{display:none}}
</style><body id="top"><small>DAEDALUS / OFFLINE INVENTORY</small>"""


def render(data, *, private=False):
    data = validate(data) if private else sanitize(data)
    nodes = {q["name"]: q for q in data["qubes"]}
    ids = {name: f"q{i}" for i, name in enumerate(nodes)}
    unknown = {(w["qube"], w["field"]) for w in data["warnings"]}
    loops = {g: {n for loop in cycles(nodes, g) for n in loop}
             for g in ("network", "template")}

    def link(name):
        return f'<a href="#{ids[name]}">{escape(name)}</a>'

    def edge(name, field, target):
        if (name, field) in unknown:
            return "<strong>Unknown</strong>"
        if target is None:
            return "None"
        if target not in nodes:
            return f"<strong>Missing · {escape(target)}</strong>"
        warning = ""
        if field == "netvm" and nodes[target]["provides_network"] is False:
            warning = "<strong>Provider disabled</strong>"
        return "→ " + link(target) + warning

    mode = "Private names" if private else "Pseudonyms"
    status = "Complete" if data["complete"] else "Partial"
    out = [HEADER, "<h1>Dependency map</h1>",
           f"<b>{len(nodes)} qubes · {status} · {mode}</b>",
           "<p>Follow arrows from a consumer to its provider or template. "
           "Configured links only. Topology can identify a system. "
           "Roles and backup checks omitted.</p>"]
    if unknown:
        out.append(f"<details open><summary>{len(unknown)} unavailable fields</summary>")
        for name, field in sorted(unknown):
            # Avoid disclosing which qubes have unreadable backup settings.
            if field != "include_in_backups":
                out.append(f"<div>{link(name)} · {escape(field)}</div>")
        out.append("<p>Backup details withheld.</p></details>")
    out.append("<nav><b>Qube</b><b>NetVM</b><b>Template</b></nav>")
    for name, q in nodes.items():
        net = q["netvm"]
        badges = "".join(f"<strong>{g} cycle</strong>" for g in loops if name in loops[g])
        out.append(f'<article tabindex="-1" id="{ids[name]}">'
                   f'<div><span>{escape(q["class"])}</span><b>{escape(name)}</b>{badges}</div>'
                   f'<div><span>NetVM · {escape(net["origin"])}</span>'
                   f'{edge(name, "netvm", net["value"])}</div>'
                   f'<div><span>Template</span>{edge(name, "template", q["template"])}</div>'
                   '</article>')
    return "\n".join(out + ['<a href="#top">Back to top</a></body></html>'])
