"""
QA Accessibility Checker
Analyzes any URL for WCAG accessibility violations using Playwright + axe-core.
Author: Fátima Ocaña — fatimaqa.com
"""

import json
import sys
from datetime import datetime
from playwright.sync_api import sync_playwright

import os
_DIR = os.path.dirname(os.path.abspath(__file__))
AXE_JS_PATH = os.path.join(_DIR, "node_modules", "axe-core", "axe.min.js")

IMPACT_ORDER = {"critical": 0, "serious": 1, "moderate": 2, "minor": 3}
IMPACT_COLORS = {
    "critical": "#dc2626",
    "serious":  "#ea580c",
    "moderate": "#ca8a04",
    "minor":    "#16a34a",
}
IMPACT_EMOJI = {
    "critical": "🔴",
    "serious":  "🟠",
    "moderate": "🟡",
    "minor":    "🟢",
}

def run_axe(url: str) -> dict:
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage"])
        page = browser.new_page()
        page.goto(url, wait_until="networkidle", timeout=30000)

        # Inject axe-core from local file
        page.add_script_tag(path=AXE_JS_PATH)
        page.wait_for_function("typeof axe !== 'undefined'")

        # Run axe
        results = page.evaluate("""
            async () => {
                return await axe.run(document, {
                    runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa', 'best-practice'] }
                });
            }
        """)
        browser.close()
    return results


def build_report(url: str, results: dict) -> str:
    violations = sorted(results.get("violations", []), key=lambda v: IMPACT_ORDER.get(v.get("impact","minor"), 4))
    passes     = results.get("passes", [])
    incomplete = results.get("incomplete", [])
    ts         = datetime.now().strftime("%d/%m/%Y %H:%M")

    total_v    = len(violations)
    total_p    = len(passes)
    total_i    = len(incomplete)

    by_impact  = {}
    for v in violations:
        imp = v.get("impact", "minor")
        by_impact[imp] = by_impact.get(imp, 0) + 1

    score = max(0, 100 - sum({
        "critical": 25, "serious": 15, "moderate": 7, "minor": 3
    }.get(imp, 0) * count for imp, count in by_impact.items()))

    score_color = "#16a34a" if score >= 80 else "#ca8a04" if score >= 50 else "#dc2626"

    # --- Violations HTML ---
    violations_html = ""
    if not violations:
        violations_html = '<div class="no-issues">✅ No se encontraron violaciones de accesibilidad.</div>'
    else:
        for v in violations:
            imp     = v.get("impact", "minor")
            color   = IMPACT_COLORS.get(imp, "#6b7280")
            emoji   = IMPACT_EMOJI.get(imp, "⚪")
            nodes   = v.get("nodes", [])
            tags    = " ".join(f'<span class="tag">{t}</span>' for t in v.get("tags", [])[:4])
            help_url= v.get("helpUrl", "#")

            nodes_html = ""
            for n in nodes[:3]:
                target = ", ".join(str(t) for t in n.get("target", []))
                snippet = n.get("html", "")[:120].replace("<","&lt;").replace(">","&gt;")
                msg = n.get("failureSummary","").replace("\n"," ")[:200]
                nodes_html += f"""
                <div class="node-item">
                    <div class="node-target">🎯 <code>{target}</code></div>
                    <div class="node-snippet"><code>{snippet}</code></div>
                    <div class="node-msg">{msg}</div>
                </div>"""

            more = f'<div class="more-nodes">… y {len(nodes)-3} elemento(s) más</div>' if len(nodes) > 3 else ""

            violations_html += f"""
            <div class="violation-card">
                <div class="violation-header" style="border-left:4px solid {color}">
                    <div class="v-title">{emoji} <strong>{v.get('id','')}</strong> — {v.get('description','')}</div>
                    <span class="badge" style="background:{color}">{imp.upper()}</span>
                </div>
                <div class="violation-body">
                    <p class="v-help">{v.get('help','')} — <a href="{help_url}" target="_blank">Ver criterio WCAG →</a></p>
                    <div class="tags-row">{tags}</div>
                    <div class="nodes-section">
                        <strong>Elementos afectados ({len(nodes)}):</strong>
                        {nodes_html}{more}
                    </div>
                </div>
            </div>"""

    # --- Summary bars ---
    summary_bars = "".join(
        f'<div class="impact-bar"><span class="impact-label" style="color:{IMPACT_COLORS[imp]}">'
        f'{IMPACT_EMOJI[imp]} {imp.capitalize()}</span>'
        f'<span class="impact-count" style="background:{IMPACT_COLORS[imp]}">{by_impact.get(imp,0)}</span></div>'
        for imp in ["critical","serious","moderate","minor"]
    )

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Accessibility Report — {url}</title>
<style>
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#f1f5f9;color:#1e293b;min-height:100vh}}
  .header{{background:linear-gradient(135deg,#1a1a2e 0%,#16213e 100%);color:white;padding:40px 32px 32px;}}
  .header h1{{font-size:1.6rem;font-weight:700;margin-bottom:6px}}
  .header .url{{color:#94a3b8;font-size:.9rem;word-break:break-all}}
  .header .meta{{color:#64748b;font-size:.8rem;margin-top:8px}}
  .container{{max-width:960px;margin:0 auto;padding:28px 16px}}
  .score-row{{display:flex;gap:16px;margin-bottom:24px;flex-wrap:wrap}}
  .score-card{{background:white;border-radius:12px;padding:24px 28px;flex:1;min-width:160px;box-shadow:0 1px 4px rgba(0,0,0,.08)}}
  .score-card .label{{font-size:.75rem;text-transform:uppercase;letter-spacing:.05em;color:#64748b;margin-bottom:6px}}
  .score-card .value{{font-size:2.2rem;font-weight:800;line-height:1}}
  .impact-summary{{background:white;border-radius:12px;padding:20px 24px;margin-bottom:24px;box-shadow:0 1px 4px rgba(0,0,0,.08)}}
  .impact-summary h3{{font-size:.85rem;text-transform:uppercase;letter-spacing:.05em;color:#64748b;margin-bottom:14px}}
  .impact-bars{{display:flex;gap:16px;flex-wrap:wrap}}
  .impact-bar{{display:flex;align-items:center;gap:8px}}
  .impact-label{{font-size:.85rem;font-weight:600;min-width:90px}}
  .impact-count{{background:#e2e8f0;border-radius:20px;padding:2px 10px;font-size:.8rem;font-weight:700;color:white}}
  .section-title{{font-size:1rem;font-weight:700;margin-bottom:14px;color:#1a1a2e}}
  .violation-card{{background:white;border-radius:10px;margin-bottom:14px;box-shadow:0 1px 4px rgba(0,0,0,.07);overflow:hidden}}
  .violation-header{{display:flex;justify-content:space-between;align-items:flex-start;padding:14px 18px;gap:12px}}
  .v-title{{font-size:.9rem;color:#1e293b;flex:1}}
  .badge{{font-size:.7rem;font-weight:700;padding:3px 10px;border-radius:20px;color:white;white-space:nowrap}}
  .violation-body{{padding:0 18px 16px;border-top:1px solid #f1f5f9}}
  .v-help{{font-size:.83rem;color:#475569;margin:10px 0 8px}}
  .v-help a{{color:#e94560;text-decoration:none}}
  .tags-row{{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}}
  .tag{{background:#eff6ff;color:#1d4ed8;border-radius:4px;padding:2px 8px;font-size:.72rem;font-weight:600}}
  .nodes-section{{background:#f8fafc;border-radius:8px;padding:12px 14px}}
  .nodes-section strong{{font-size:.8rem;color:#475569;display:block;margin-bottom:8px}}
  .node-item{{border-bottom:1px solid #e2e8f0;padding:8px 0}}
  .node-item:last-child{{border-bottom:none}}
  .node-target{{font-size:.78rem;color:#475569;margin-bottom:3px}}
  .node-snippet{{background:#1e293b;color:#7dd3fc;border-radius:4px;padding:4px 8px;font-size:.72rem;margin:4px 0;overflow-x:auto}}
  .node-msg{{font-size:.76rem;color:#64748b;margin-top:3px}}
  .more-nodes{{font-size:.75rem;color:#94a3b8;padding-top:6px;font-style:italic}}
  .no-issues{{background:#f0fdf4;border:1px solid #bbf7d0;border-radius:10px;padding:20px;color:#15803d;font-weight:600;text-align:center}}
  .footer{{text-align:center;padding:32px;color:#94a3b8;font-size:.78rem}}
  .footer a{{color:#e94560;text-decoration:none}}
</style>
</head>
<body>
<div class="header">
  <h1>♿ Accessibility Report</h1>
  <div class="url">🔗 {url}</div>
  <div class="meta">Generado el {ts} · WCAG 2.0/2.1 AA · axe-core 4.9.1</div>
</div>
<div class="container">

  <div class="score-row">
    <div class="score-card">
      <div class="label">Puntuación</div>
      <div class="value" style="color:{score_color}">{score}</div>
    </div>
    <div class="score-card">
      <div class="label">Violaciones</div>
      <div class="value" style="color:#dc2626">{total_v}</div>
    </div>
    <div class="score-card">
      <div class="label">Superados</div>
      <div class="value" style="color:#16a34a">{total_p}</div>
    </div>
    <div class="score-card">
      <div class="label">A revisar</div>
      <div class="value" style="color:#ca8a04">{total_i}</div>
    </div>
  </div>

  <div class="impact-summary">
    <h3>Resumen por impacto</h3>
    <div class="impact-bars">{summary_bars}</div>
  </div>

  <div class="section-title">🚨 Violaciones encontradas ({total_v})</div>
  {violations_html}

</div>
<div class="footer">
  Generado con <strong>QA Accessibility Checker</strong> por <a href="https://fatimaqa.com" target="_blank">Fátima Ocaña · fatimaqa.com</a>
</div>
</body>
</html>"""


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else "https://fatimaqa.com"
    print(f"🔍 Analizando: {url}")
    print("⏳ Ejecutando axe-core... (puede tardar unos segundos)")

    results = run_axe(url)
    html    = build_report(url, results)

    out = "accessibility-report.html"
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)

    violations = results.get("violations", [])
    print(f"\n✅ Análisis completado")
    print(f"   Violaciones: {len(violations)}")
    print(f"   Superados:   {len(results.get('passes', []))}")
    print(f"   A revisar:   {len(results.get('incomplete', []))}")
    print(f"\n📄 Informe guardado en: {out}")
    return results


if __name__ == "__main__":
    main()
