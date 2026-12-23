"""Generate separate and combined Panchapakshi pattern visualizations."""

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "output"

BIRDS = ["Vulture", "Owl", "Crow", "Cock", "Peacock"]
BIRD_COLORS = {
    "Vulture": "#f59e0b",
    "Owl": "#a78bfa",
    "Crow": "#38bdf8",
    "Cock": "#fb7185",
    "Peacock": "#34d399",
}


def load_data():
    with (DATA_DIR / "relationships.json").open("r", encoding="utf-8") as f:
        relationships = json.load(f)
    with (DATA_DIR / "panchapakshi_data.json").open("r", encoding="utf-8") as f:
        yamam_data = json.load(f)
    return relationships, yamam_data


def build_pentagram_svg(relationships: dict, paksha: str) -> str:
    width, height = 520, 480
    cx, cy, radius = 260, 240, 165
    coords = {}
    for idx, bird in enumerate(BIRDS):
        angle = -math.pi / 2 + idx * (2 * math.pi / len(BIRDS))
        coords[bird] = (cx + radius * math.cos(angle), cy + radius * math.sin(angle))

    rel_map = relationships[paksha]
    lines = []
    drawn = set()
    for b1 in BIRDS:
        x1, y1 = coords[b1]
        for b2 in rel_map[b1]["friends"]:
            pair = tuple(sorted([b1, b2]))
            if pair in drawn:
                continue
            drawn.add(pair)
            x2, y2 = coords[b2]
            lines.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="#10b981" stroke-width="3" stroke-opacity="0.75" />'
            )
        for b2 in rel_map[b1]["enemies"]:
            pair = tuple(sorted([b1, b2]))
            if pair in drawn:
                continue
            drawn.add(pair)
            x2, y2 = coords[b2]
            lines.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="#ef4444" stroke-width="2.5" stroke-dasharray="6 5" stroke-opacity="0.75" />'
            )

    nodes = []
    for bird in BIRDS:
        x, y = coords[bird]
        color = BIRD_COLORS[bird]
        nodes.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="30" fill="#0f172a" stroke="{color}" stroke-width="3.5" />'
            f'<text x="{x:.1f}" y="{y + 5:.1f}" fill="#f8fafc" font-family="Segoe UI, sans-serif" '
            f'font-size="13" font-weight="600" text-anchor="middle">{bird}</text>'
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'style="background:#020617;border-radius:12px;">'
        f'<text x="260" y="34" fill="#f8fafc" font-family="Segoe UI, sans-serif" '
        f'font-size="18" font-weight="700" text-anchor="middle">5-Bird Network — {paksha}</text>'
        f'<text x="260" y="458" fill="#94a3b8" font-family="Segoe UI, sans-serif" '
        f'font-size="12" text-anchor="middle">Solid Green = Friends  |  Dashed Red = Enemies</text>'
        + "".join(lines)
        + "".join(nodes)
        + "</svg>"
    )


COMMON_CSS = """
  * { box-sizing: border-box; }
  body {
    margin: 0; padding: 24px;
    background: #020617; color: #f8fafc;
    font-family: "Segoe UI", system-ui, sans-serif;
  }
  h1, h2, h3 { margin: 0 0 12px 0; }
  .subtitle { color: #94a3b8; margin-bottom: 20px; font-size: 14px; }
  .card {
    background: #0f172a; border: 1px solid #1e293b;
    border-radius: 14px; padding: 18px;
  }
  .controls {
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
    margin-bottom: 16px;
  }
  select, button {
    background: #1e293b; color: #f8fafc; border: 1px solid #334155;
    border-radius: 8px; padding: 7px 12px; font-size: 13px; cursor: pointer;
  }
  button.active { background: #4f46e5; border-color: #6366f1; }
  .grid-2 {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(440px, 1fr));
    gap: 18px;
  }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td {
    border: 1px solid #1e293b; padding: 8px 6px; text-align: center;
  }
  th { background: #1e293b; color: #cbd5e1; }
  .pill {
    display: inline-block; padding: 2px 8px; border-radius: 999px;
    font-size: 11px; font-weight: 600;
  }
  .info-box {
    margin-top: 12px; padding: 12px; border-radius: 10px;
    background: #1e293b; font-size: 13px; line-height: 1.5;
  }
  .navbar {
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
    padding-bottom: 16px; margin-bottom: 20px; border-bottom: 1px solid #1e293b;
  }
  .navbar .brand {
    font-weight: 700; font-size: 15px; color: #f8fafc; margin-right: auto;
  }
  .navbar a {
    text-decoration: none; color: #cbd5e1; background: #0f172a;
    border: 1px solid #334155; padding: 6px 12px; border-radius: 8px; font-size: 13px;
  }
  .navbar a.active {
    background: #4f46e5; border-color: #6366f1; color: #ffffff;
  }
"""


def render_navbar(active_page: str) -> str:
    links = [
        ("index.html", "Combined Dashboard"),
        ("bird_pentagram.html", "5-Bird Pentagram"),
        ("yamam_heatmap.html", "Yamam Heatmap"),
    ]
    items = []
    for href, label in links:
        cls = ' class="active"' if href == active_page else ""
        items.append(f'<a href="{href}"{cls}>{label}</a>')
    return (
        '<nav class="navbar">'
        '<span class="brand">Panchapakshi Patterns</span>'
        + "".join(items)
        + "</nav>"
    )

PENTAGRAM_JS = """
  const BIRDS = ["Vulture", "Owl", "Crow", "Cock", "Peacock"];
  const COLORS = {
    Vulture: "#f59e0b", Owl: "#a78bfa", Crow: "#38bdf8", Cock: "#fb7185", Peacock: "#34d399"
  };

  function renderPentagram(containerId, infoId, paksha, selectedBird, onSelectBird) {
    const svg = document.getElementById(containerId);
    const info = document.getElementById(infoId);
    const cx = 250, cy = 220, r = 155;
    const coords = {};
    BIRDS.forEach((b, i) => {
      const a = -Math.PI / 2 + (i * 2 * Math.PI) / BIRDS.length;
      coords[b] = { x: cx + r * Math.cos(a), y: cy + r * Math.sin(a) };
    });

    const rel = RELATIONSHIPS[paksha];
    let html = "";
    const drawn = new Set();

    BIRDS.forEach(b1 => {
      rel[b1].friends.forEach(b2 => {
        const key = [b1, b2].sort().join("-");
        if (drawn.has(key)) return;
        drawn.add(key);
        const dim = selectedBird && selectedBird !== b1 && selectedBird !== b2 ? 0.15 : 0.85;
        html += `<line x1="${coords[b1].x}" y1="${coords[b1].y}" x2="${coords[b2].x}" y2="${coords[b2].y}"
          stroke="#10b981" stroke-width="3" stroke-opacity="${dim}" />`;
      });
      rel[b1].enemies.forEach(b2 => {
        const key = [b1, b2].sort().join("-");
        if (drawn.has(key)) return;
        drawn.add(key);
        const dim = selectedBird && selectedBird !== b1 && selectedBird !== b2 ? 0.15 : 0.85;
        html += `<line x1="${coords[b1].x}" y1="${coords[b1].y}" x2="${coords[b2].x}" y2="${coords[b2].y}"
          stroke="#ef4444" stroke-width="2.5" stroke-dasharray="6 5" stroke-opacity="${dim}" />`;
      });
    });

    BIRDS.forEach(b => {
      const { x, y } = coords[b];
      const active = selectedBird === b;
      html += `
        <g style="cursor:pointer" data-bird="${b}">
          <circle cx="${x}" cy="${y}" r="${active ? 34 : 29}" fill="#0f172a"
            stroke="${COLORS[b]}" stroke-width="${active ? 4.5 : 3}" />
          <text x="${x}" y="${y + 5}" fill="#f8fafc" font-size="13" font-weight="600"
            text-anchor="middle">${b}</text>
        </g>`;
    });

    svg.innerHTML = html;
    svg.querySelectorAll("g[data-bird]").forEach(el => {
      el.addEventListener("click", () => onSelectBird(el.getAttribute("data-bird")));
    });

    const d = rel[selectedBird];
    info.innerHTML = `
      <strong>${selectedBird} (${paksha})</strong><br/>
      <span style="color:#34d399">Friends:</span> ${d.friends.join(", ")} &nbsp;|&nbsp;
      <span style="color:#f87171">Enemies:</span> ${d.enemies.join(", ")}<br/>
      <span style="color:#fbbf24">Ruling (Day):</span> ${d.rulingDays.dayTime.join(", ")} &nbsp;|&nbsp;
      <span style="color:#a78bfa">Ruling (Night):</span> ${d.rulingDays.nightTime.join(", ")} &nbsp;|&nbsp;
      <span style="color:#94a3b8">Death Days:</span> ${d.deathDays.join(", ")}
    `;
  }
"""

HEATMAP_JS = """
  function powerBg(pf) {
    if (pf >= 0.75) return "rgba(16, 185, 129, 0.35)";
    if (pf >= 0.5) return "rgba(52, 211, 153, 0.22)";
    if (pf >= 0.3) return "rgba(251, 191, 36, 0.20)";
    return "rgba(239, 68, 68, 0.24)";
  }

  function renderHeatmap(containerId, bird, paksha, timeOfDay, weekday) {
    const el = document.getElementById(containerId);
    const yamams = YAMAM_DATA[bird][paksha][timeOfDay][weekday];
    let rows = "";
    yamams.forEach(y => {
      let cells = "";
      y.subActivities.forEach(sub => {
        cells += `
          <td style="background:${powerBg(sub.powerFactor)}">
            <div style="font-weight:700">${sub.powerFactor}</div>
            <div style="font-size:11px;color:#cbd5e1">${sub.bird} (${sub.activity})</div>
            <div style="font-size:10px;color:#94a3b8">${sub.standardDuration}m • ${sub.relation}</div>
          </td>`;
      });
      rows += `
        <tr>
          <th>Y${y.yamam}<br/><span style="font-size:11px;font-weight:400;color:#94a3b8">${y.mainActivity}</span></th>
          ${cells}
        </tr>`;
    });

    el.innerHTML = `
      <table>
        <thead>
          <tr>
            <th>Yamam</th>
            <th>Sub 1</th><th>Sub 2</th><th>Sub 3</th><th>Sub 4</th><th>Sub 5</th>
          </tr>
        </thead>
        <tbody>${rows}</tbody>
      </table>`;
  }
"""


def write_pentagram_html(relationships: dict) -> Path:
    path = OUT_DIR / "bird_pentagram.html"
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>5-Bird Relationship Pentagram</title>
  <style>{COMMON_CSS}</style>
</head>
<body>
  {render_navbar("bird_pentagram.html")}
  <h1>5-Bird Relationship Pentagram</h1>
  <div class="subtitle">Solid green = Friends &nbsp;|&nbsp; Dashed red = Enemies &nbsp;|&nbsp; Click any bird node to inspect</div>
  <div class="card" style="max-width:560px">
    <div class="controls">
      <button id="btn-sukla" class="active">Suklapaksha</button>
      <button id="btn-krishna">Krishnapaksha</button>
    </div>
    <svg id="pentagram" viewBox="0 0 500 440" style="width:100%;height:auto;"></svg>
    <div id="bird-info" class="info-box"></div>
  </div>
  <script>
    const RELATIONSHIPS = {json.dumps(relationships)};
    {PENTAGRAM_JS}
    let paksha = "Suklapaksha";
    let selectedBird = "Vulture";
    const draw = () => renderPentagram("pentagram", "bird-info", paksha, selectedBird, b => {{ selectedBird = b; draw(); }});
    document.getElementById("btn-sukla").onclick = () => {{
      paksha = "Suklapaksha";
      document.getElementById("btn-sukla").classList.add("active");
      document.getElementById("btn-krishna").classList.remove("active");
      draw();
    }};
    document.getElementById("btn-krishna").onclick = () => {{
      paksha = "Krishnapaksha";
      document.getElementById("btn-krishna").classList.add("active");
      document.getElementById("btn-sukla").classList.remove("active");
      draw();
    }};
    draw();
  </script>
</body>
</html>"""
    path.write_text(html, encoding="utf-8")
    return path


def write_heatmap_html(yamam_data: dict) -> Path:
    path = OUT_DIR / "yamam_heatmap.html"
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Yamam Power & Duration Heatmap</title>
  <style>{COMMON_CSS}</style>
</head>
<body>
  {render_navbar("yamam_heatmap.html")}
  <h1>Yamam Power &amp; Duration Heatmap</h1>
  <div class="subtitle">Values show powerFactor, sub-bird activity, standardDuration (minutes), and relationship</div>
  <div class="card">
    <div class="controls">
      <select id="bird">
        <option>Vulture</option><option>Owl</option><option>Crow</option><option>Cock</option><option>Peacock</option>
      </select>
      <select id="paksha">
        <option>Suklapaksha</option><option>Krishnapaksha</option>
      </select>
      <select id="tod">
        <option>Day</option><option>Night</option>
      </select>
      <select id="weekday">
        <option>Sunday</option><option>Monday</option><option>Tuesday</option>
        <option>Wednesday</option><option>Thursday</option><option>Friday</option><option>Saturday</option>
      </select>
    </div>
    <div id="heatmap"></div>
  </div>
  <script>
    const YAMAM_DATA = {json.dumps(yamam_data)};
    {HEATMAP_JS}
    const draw = () => renderHeatmap(
      "heatmap",
      document.getElementById("bird").value,
      document.getElementById("paksha").value,
      document.getElementById("tod").value,
      document.getElementById("weekday").value
    );
    ["bird", "paksha", "tod", "weekday"].forEach(id => document.getElementById(id).onchange = draw);
    draw();
  </script>
</body>
</html>"""
    path.write_text(html, encoding="utf-8")
    return path


def write_combined_html(relationships: dict, yamam_data: dict) -> Path:
    path = OUT_DIR / "combined_dashboard.html"
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Panchapakshi Patterns — Combined Dashboard</title>
  <style>{COMMON_CSS}</style>
</head>
<body>
  {render_navbar("index.html")}
  <h1>Panchapakshi Patterns — Combined View</h1>
  <div class="subtitle">Click any bird in the pentagram to update both its relationship network and its Yamam power matrix</div>
  <div class="controls">
    <select id="paksha">
      <option>Suklapaksha</option><option>Krishnapaksha</option>
    </select>
    <select id="tod">
      <option>Day</option><option>Night</option>
    </select>
    <select id="weekday">
      <option>Sunday</option><option>Monday</option><option>Tuesday</option>
      <option>Wednesday</option><option>Thursday</option><option>Friday</option><option>Saturday</option>
    </select>
  </div>
  <div class="grid-2">
    <div class="card">
      <h3>5-Bird Relationship Pentagram</h3>
      <svg id="pentagram" viewBox="0 0 500 440" style="width:100%;height:auto;"></svg>
      <div id="bird-info" class="info-box"></div>
    </div>
    <div class="card">
      <h3 id="matrix-title">Yamam Power Matrix — Vulture</h3>
      <div id="heatmap"></div>
    </div>
  </div>
  <script>
    const RELATIONSHIPS = {json.dumps(relationships)};
    const YAMAM_DATA = {json.dumps(yamam_data)};
    {PENTAGRAM_JS}
    {HEATMAP_JS}
    let selectedBird = "Vulture";
    const drawAll = () => {{
      const paksha = document.getElementById("paksha").value;
      const tod = document.getElementById("tod").value;
      const weekday = document.getElementById("weekday").value;
      document.getElementById("matrix-title").textContent = "Yamam Power Matrix — " + selectedBird;
      renderPentagram("pentagram", "bird-info", paksha, selectedBird, b => {{ selectedBird = b; drawAll(); }});
      renderHeatmap("heatmap", selectedBird, paksha, tod, weekday);
    }};
    ["paksha", "tod", "weekday"].forEach(id => document.getElementById(id).onchange = drawAll);
    drawAll();
  </script>
</body>
</html>"""
    path.write_text(html, encoding="utf-8")
    return path


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    relationships, yamam_data = load_data()

    for paksha in ("Suklapaksha", "Krishnapaksha"):
        svg_path = OUT_DIR / f"pentagram_{paksha.lower()}.svg"
        svg_path.write_text(build_pentagram_svg(relationships, paksha), encoding="utf-8")

    p1 = write_pentagram_html(relationships)
    p2 = write_heatmap_html(yamam_data)
    p3 = write_combined_html(relationships, yamam_data)
    index_path = OUT_DIR / "index.html"
    index_path.write_text(p3.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"Generated:\n  {index_path}\n  {p1}\n  {p2}\n  {p3}")


if __name__ == "__main__":
    main()
