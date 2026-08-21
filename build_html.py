from __future__ import annotations

import html
import re
from pathlib import Path

import markdown


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "index.html"

PAGES = [
    ("overview", "Overview", Path("README.md")),
    ("seasonal-raider-system", "Seasonal Raider System", Path("policies/seasonal-raider-system.md")),
    ("raider-expectations", "Raider Expectations", Path("policies/raider-expectations.md")),
    ("loot-policy", "Loot Policy", Path("policies/loot-policy.md")),
    ("gearing-plan", "Season 2 Gearing Plan", Path("season-2/gearing-plan.md")),
    ("resources", "Season 2 Resources", Path("season-2/resources.md")),
    ("bosses", "Venomous Abyss Bosses", Path("season-2/bosses.md")),
]

PAGE_IDS = {path.as_posix(): page_id for page_id, _, path in PAGES}
LOCAL_LINK = re.compile(r"(\[[^\]]+\]\()([^)]+\.md)(#[^)]*)?(\))")


def rewrite_local_links(text: str, source: Path) -> str:
    def replace(match: re.Match[str]) -> str:
        target = (source.parent / match.group(2)).resolve()
        try:
            relative = target.relative_to(ROOT).as_posix()
        except ValueError:
            return match.group(0)

        page_id = PAGE_IDS.get(relative)
        if not page_id:
            return match.group(0)

        fragment = match.group(3) or ""
        return f"{match.group(1)}#{page_id}{fragment}{match.group(4)}"

    return LOCAL_LINK.sub(replace, text)


def render_page(page_id: str, label: str, source: Path) -> str:
    markdown_text = source.read_text(encoding="utf-8")
    markdown_text = rewrite_local_links(markdown_text, source)
    rendered = markdown.markdown(
        markdown_text,
        extensions=["extra", "sane_lists", "toc"],
        output_format="html5",
    )
    rendered = re.sub(
        r'<a href="(https?://[^"]+)"',
        r'<a href="\1" target="_blank" rel="noopener noreferrer"',
        rendered,
    )
    source_href = source.relative_to(ROOT).as_posix()
    return f'''<section id="{page_id}" class="wiki-section" data-title="{html.escape(label)}">
      {rendered}
      <p class="source-link"><a href="{html.escape(source_href)}">View source Markdown</a></p>
    </section>'''


nav_items = "\n".join(
    f'<a href="#{page_id}" data-section="{page_id}">{html.escape(label)}</a>'
    for page_id, label, _ in PAGES
)
sections = "\n".join(render_page(page_id, label, ROOT / path) for page_id, label, path in PAGES)

document = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="High Steakz guild policies and Midnight Season 2 raid wiki">
  <title>High Steakz — Policy & Season 2 Wiki</title>
  <style>
    :root {{
      color-scheme: dark;
      --bg: #11131a;
      --panel: #181b24;
      --panel-2: #202430;
      --text: #e8eaf0;
      --muted: #a9afbf;
      --accent: #f0a54a;
      --accent-soft: rgba(240, 165, 74, .14);
      --link: #86b7ff;
      --border: #303647;
      --danger: #ff8c8c;
      --radius: 12px;
      --sidebar: 270px;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: radial-gradient(circle at 80% -10%, #2b2130 0, transparent 34rem), var(--bg);
      color: var(--text);
      font: 16px/1.65 Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }}
    a {{ color: var(--link); text-underline-offset: 3px; }}
    a:hover {{ color: #b6d3ff; }}
    .layout {{ display: grid; grid-template-columns: var(--sidebar) minmax(0, 1fr); min-height: 100vh; }}
    aside {{
      position: sticky;
      top: 0;
      height: 100vh;
      overflow-y: auto;
      padding: 24px 18px;
      background: rgba(24, 27, 36, .94);
      border-right: 1px solid var(--border);
      backdrop-filter: blur(14px);
    }}
    .brand {{ margin: 0 0 4px; color: var(--accent); font-size: 1.1rem; letter-spacing: .02em; }}
    .subtitle {{ margin: 0 0 20px; color: var(--muted); font-size: .82rem; }}
    #search {{
      width: 100%;
      margin-bottom: 18px;
      padding: 10px 12px;
      color: var(--text);
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      outline: none;
    }}
    #search:focus {{ border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }}
    nav {{ display: grid; gap: 4px; }}
    nav a {{
      padding: 9px 11px;
      border-radius: 7px;
      color: var(--muted);
      text-decoration: none;
      font-size: .92rem;
    }}
    nav a:hover, nav a.active {{ color: var(--text); background: var(--accent-soft); }}
    nav a.active {{ box-shadow: inset 3px 0 var(--accent); }}
    main {{ width: min(100%, 1050px); padding: 48px 52px 100px; }}
    .wiki-section {{
      margin-bottom: 52px;
      padding: 36px 40px;
      background: linear-gradient(180deg, rgba(32, 36, 48, .92), rgba(24, 27, 36, .92));
      border: 1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: 0 18px 45px rgba(0, 0, 0, .2);
      scroll-margin-top: 24px;
    }}
    .wiki-section[hidden] {{ display: none; }}
    h1, h2, h3, h4 {{ line-height: 1.25; color: #fff; scroll-margin-top: 24px; }}
    h1 {{ margin-top: 0; font-size: clamp(1.8rem, 4vw, 2.5rem); }}
    h2 {{ margin-top: 2.2rem; padding-bottom: .35rem; border-bottom: 1px solid var(--border); font-size: 1.45rem; }}
    h3 {{ margin-top: 1.7rem; font-size: 1.15rem; }}
    p, li {{ max-width: 80ch; }}
    blockquote {{
      margin: 1.25rem 0;
      padding: 12px 18px;
      border-left: 4px solid var(--accent);
      background: var(--accent-soft);
      color: #f4ddc0;
    }}
    code {{ padding: .18em .38em; border-radius: 5px; background: #0e1016; color: #ffd09a; }}
    table {{ width: 100%; margin: 1.25rem 0; border-collapse: collapse; font-size: .93rem; }}
    th, td {{ padding: 11px 12px; border: 1px solid var(--border); text-align: left; vertical-align: top; }}
    th {{ background: var(--accent-soft); color: #fff; }}
    tr:nth-child(even) td {{ background: rgba(255, 255, 255, .018); }}
    hr {{ border: 0; border-top: 1px solid var(--border); }}
    .source-link {{ margin-top: 2.5rem; padding-top: 1rem; border-top: 1px dashed var(--border); font-size: .85rem; }}
    .source-link a {{ color: var(--muted); }}
    #empty {{ display: none; color: var(--muted); padding: 40px; }}
    @media (max-width: 820px) {{
      .layout {{ display: block; }}
      aside {{ position: relative; width: 100%; height: auto; border-right: 0; border-bottom: 1px solid var(--border); }}
      nav {{ grid-template-columns: repeat(auto-fit, minmax(155px, 1fr)); }}
      main {{ padding: 24px 14px 70px; }}
      .wiki-section {{ padding: 24px 20px; }}
      table {{ display: block; overflow-x: auto; }}
    }}
    @media print {{
      aside {{ display: none; }}
      .layout {{ display: block; }}
      main {{ width: 100%; padding: 0; }}
      .wiki-section {{ break-before: page; box-shadow: none; border: 0; }}
      body {{ background: white; color: black; }}
      h1, h2, h3, h4 {{ color: black; }}
      a {{ color: #0645ad; }}
    }}
  </style>
</head>
<body>
  <div class="layout">
    <aside>
      <p class="brand">High Steakz</p>
      <p class="subtitle">Policy & Midnight Season 2 Wiki</p>
      <label for="search" class="subtitle">Search this archive</label>
      <input id="search" type="search" placeholder="Policy, boss, bonus roll…" autocomplete="off">
      <nav aria-label="Wiki sections">{nav_items}</nav>
    </aside>
    <main>
      <p id="empty">No sections match your search.</p>
      {sections}
    </main>
  </div>
  <script>
    const search = document.querySelector('#search');
    const sections = [...document.querySelectorAll('.wiki-section')];
    const links = [...document.querySelectorAll('nav a')];
    const empty = document.querySelector('#empty');

    search.addEventListener('input', () => {{
      const query = search.value.trim().toLowerCase();
      let visible = 0;
      for (const section of sections) {{
        const match = !query || section.textContent.toLowerCase().includes(query);
        section.hidden = !match;
        if (match) visible++;
      }}
      empty.style.display = visible ? 'none' : 'block';
    }});

    const observer = new IntersectionObserver(entries => {{
      const visible = entries.filter(entry => entry.isIntersecting).sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
      if (!visible) return;
      links.forEach(link => link.classList.toggle('active', link.dataset.section === visible.target.id));
    }}, {{ rootMargin: '-15% 0px -70% 0px', threshold: [0, .2, .6] }});
    sections.forEach(section => observer.observe(section));
  </script>
</body>
</html>
'''

OUTPUT.write_text(document, encoding="utf-8")
print(f"Wrote {OUTPUT}")
