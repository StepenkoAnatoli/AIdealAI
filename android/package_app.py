"""Build one self-contained document from the two tested AIdealAI pages."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def part(text, start, end):
    before, found, rest = text.partition(start)
    if not found or end not in rest:
        raise ValueError(f"Page changed, check {start!r} and {end!r}")
    return rest.split(end, 1)[0]


def build():
    dashboard = (ROOT / "world.html").read_text(encoding="utf-8")
    village = (ROOT / "index.html").read_text(encoding="utf-8")
    # Keep the local simulation and weights. The server-based chat is desktop only.
    sim = part(village, "<script>", "</script>")
    sim = sim[:sim.index("let world, history=")] + "let world;\n" + sim[sim.index("function render(){"):]
    sim = sim.replace("    resetChat();", "    document.getElementById('villageAnswer').hidden=true;")
    sim = sim.replace("window.onresize=render;", "window.drawVillages=render;")
    form = '<form class="row" id="controls">' + part(village, '<form class="row" id="controls">', '<section id="chat">')
    details = '<details>' + part(village, '<details>', '</main>')
    details = details.replace('The AI discusses results. ', '')
    # Keep the dashboard's data and answer functions together with their original controls.
    lab = '<nav>' + part(dashboard, '<nav>', '</main>')
    logic = part(dashboard, '<script>', '</script>').replace('years.at(-1)', 'years[years.length-1]')
    template = (HERE / "shell.html").read_text(encoding="utf-8")
    sections = {
        "lab-style": part(dashboard, "<style>", "</style>"),
        "app-style": (HERE / "mobile.css").read_text(encoding="utf-8"),
        "lab": lab, "simulation": form, "details": details, "lab-js": logic, "sim-js": sim,
        "app-js": (HERE / "mobile.js").read_text(encoding="utf-8"),
    }
    for name, body in sections.items():
        marker = "<!--" + name + "-->"
        if template.count(marker) != 1:
            raise ValueError(name)
        template = template.replace(marker, body)
    if "fetch(" in template or "/chat" in template or "/*DATA*/" in template:
        raise ValueError("Unexpected network dependency or missing data")
    return template


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(build(), encoding="utf-8")
