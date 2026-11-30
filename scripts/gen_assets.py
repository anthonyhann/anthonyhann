#!/usr/bin/env python3
"""gen_assets.py — anthonyhann 主页 SVG 资产生成（header/divider/footer/项目卡）
统一色板：深海军蓝底 + 金色强调 + 天青辅助。
版式纪律：全部左对齐、不依赖 text-anchor；动画用 SVG 内嵌 CSS keyframes
（GitHub camo 允许 <img> 中的 SVG CSS 动画，附 prefers-reduced-motion 降级）。
"""
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
ASSETS.mkdir(exist_ok=True)

NAVY = "#0D1B2A"
NAVY_2 = "#13263C"
GOLD = "#E8B33C"
CYAN = "#56C8F5"
TEXT = "#E6EDF3"
MUTED = "#8CA0B3"
F = "-apple-system,'PingFang SC','Hiragino Sans GB','Microsoft YaHei','Noto Sans CJK SC',sans-serif"

ANIM_HEADER = """<style>
  @keyframes sweep{0%{transform:scaleX(0);opacity:0}15%{opacity:1}70%{transform:scaleX(1);opacity:1}100%{transform:scaleX(1);opacity:0}}
  .sweep{transform-box:fill-box;transform-origin:left center;animation:sweep 5s cubic-bezier(.6,0,.2,1) infinite}
  @keyframes drift{0%,100%{transform:translate(0,0)}50%{transform:translate(-26px,14px)}}
  .orb{animation:drift 9s ease-in-out infinite}
  @keyframes blink{0%,49.9%{opacity:1}50%,100%{opacity:.2}}
  .dot{animation:blink 1.6s steps(1) infinite}
  @media (prefers-reduced-motion: reduce){*{animation:none!important}}
</style>"""

ANIM_DIVIDER = """<style>
  @keyframes flow{to{stroke-dashoffset:-48}}
  .flow{stroke-dasharray:10 14;animation:flow 1.6s linear infinite}
  @media (prefers-reduced-motion: reduce){*{animation:none!important}}
</style>"""

ANIM_CARD = """<style>
  @keyframes bar{0%,100%{opacity:.7}50%{opacity:1}}
  .bar{animation:bar 3s ease-in-out infinite}
  @keyframes pill{0%,100%{stroke-opacity:.3}50%{stroke-opacity:.9}}
  .pill{animation:pill 3.2s ease-in-out infinite}
  @media (prefers-reduced-motion: reduce){*{animation:none!important}}
</style>"""

ANIM_FOOTER = """<style>
  @keyframes twinkle{0%,100%{opacity:.55}50%{opacity:1}}
  .tw{animation:twinkle 2.4s ease-in-out infinite}
  @media (prefers-reduced-motion: reduce){*{animation:none!important}}
</style>"""


def header(light: bool) -> str:
    bg1, bg2 = ("#F6F8FA", "#E9EEF3") if light else (NAVY_2, NAVY)
    t1 = "#1B2733" if light else TEXT
    t2 = "#4A5A6A" if light else MUTED
    a1, a2 = ("#B8860B", "#1F6FA8") if light else (GOLD, CYAN)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="220" viewBox="0 0 1200 220" font-family="{F}">
  {ANIM_HEADER}
  <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/></linearGradient></defs>
  <rect width="1200" height="220" rx="14" fill="url(#g)"/>
  <rect x="0" y="0" width="1200" height="220" rx="14" fill="none" stroke="{a1}" stroke-opacity="0.35" stroke-width="2"/>
  <circle class="orb" cx="1120" cy="30" r="90" fill="{a2}" opacity="0.10"/>
  <circle cx="60" cy="210" r="70" fill="{a1}" opacity="0.10"/>
  <text x="56" y="66" font-size="20" font-weight="600" fill="{t2}" letter-spacing="6">ANTHONY · BUILD IN PUBLIC<tspan class="dot" fill="{a1}">_</tspan></text>
  <text x="56" y="130" font-size="30" font-weight="800" fill="{t1}">为 AI Agent 造工具<tspan fill="{a1}"> —— </tspan>编排 · 技能 · 本地数据</text>
  <rect class="sweep" x="56" y="146" width="430" height="4" rx="2" fill="{a1}"/>
  <text x="56" y="184" font-size="20" fill="{t2}">Building tools for AI agents: orchestration · skills · local data.</text>
</svg>'''


def divider(light: bool) -> str:
    a1, a2 = ("#B8860B", "#1F6FA8") if light else (GOLD, CYAN)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="36" viewBox="0 0 1200 36" font-family="{F}">
  {ANIM_DIVIDER}
  <defs><linearGradient id="d" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{a1}" stop-opacity="0"/><stop offset="0.5" stop-color="{a1}"/><stop offset="1" stop-color="{a2}" stop-opacity="0"/></linearGradient></defs>
  <line class="flow" x1="60" y1="18" x2="1140" y2="18" stroke="url(#d)" stroke-width="2" stroke-linecap="round"/>
</svg>'''


def footer(light: bool) -> str:
    bg1, bg2 = ("#F6F8FA", "#E9EEF3") if light else (NAVY_2, NAVY)
    t1 = "#1B2733" if light else TEXT
    t2 = "#4A5A6A" if light else MUTED
    a1 = "#B8860B" if light else GOLD
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="140" viewBox="0 0 1200 140" font-family="{F}">
  {ANIM_FOOTER}
  <defs><linearGradient id="f" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/></linearGradient></defs>
  <rect width="1200" height="140" rx="14" fill="url(#f)"/>
  <rect x="0" y="0" width="1200" height="140" rx="14" fill="none" stroke="{a1}" stroke-opacity="0.35" stroke-width="2"/>
  <text x="56" y="66" font-size="28" font-weight="700" fill="{t1}">觉得有用的话，一颗 <tspan class="tw">star</tspan> 就是对我最大的鼓励 ⭐</text>
  <text x="56" y="108" font-size="19" fill="{t2}">If something here sparks an idea, a star means a lot. Thanks for stopping by.</text>
</svg>'''


# (repo, emoji, accent, 钩子CN, 钩子EN)
PROJECTS = [
    ("agent-mesh", "🕸️", GOLD, "一群 Agent，像团队一样干活。", "One mesh of agents, working like a team."),
    ("motion-director", "🎬", CYAN, "视频是算出来的，不是抽出来的。", "Video is computed, not sampled."),
    ("skill-creator", "⚒️", GOLD, "一句模糊的话，长成能干的 skill。", "A vague sentence grows into a working skill."),
    ("skill-eval-optimizer", "📈", CYAN, "skill 也能像模型一样训练。", "Train your skills like a model."),
    ("knowledge-wiki", "📚", GOLD, "知识是编译出来的，不是存出来的。", "Knowledge is compiled, not just stored."),
    ("token-pilot", "🧾", CYAN, "AI 账单，一抬头就看见。", "Every AI bill, right where you can see it."),
    ("chinese-history", "🏯", GOLD, "3327 件文物，件件可溯源。", "3,327 artifacts, every one traceable."),
]


def card(repo, emoji, accent, cn, en) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="240" viewBox="0 0 1200 240" font-family="{F}">
  {ANIM_CARD}
  <defs><linearGradient id="c-{repo}" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{NAVY_2}"/><stop offset="1" stop-color="{NAVY}"/></linearGradient></defs>
  <rect width="1200" height="240" rx="16" fill="url(#c-{repo})"/>
  <rect class="bar" x="0" y="0" width="8" height="240" rx="4" fill="{accent}"/>
  <text x="56" y="64" font-size="26" font-weight="700" fill="{accent}">{emoji} {repo}</text>
  <text x="56" y="140" font-size="42" font-weight="800" fill="{TEXT}">{cn}</text>
  <text x="56" y="192" font-size="22" fill="{MUTED}">{en}</text>
  <rect class="pill" x="1032" y="176" width="128" height="38" rx="19" fill="none" stroke="{accent}" stroke-opacity="0.7" stroke-width="1.5"/>
  <text x="1096" y="201" font-size="18" fill="{accent}">GitHub</text>
</svg>'''


for light in (False, True):
    suffix = "light" if light else "dark"
    (ASSETS / f"header-{suffix}.svg").write_text(header(light))
    (ASSETS / f"divider-{suffix}.svg").write_text(divider(light))
    (ASSETS / f"footer-{suffix}.svg").write_text(footer(light))
for p in PROJECTS:
    (ASSETS / f"card-{p[0]}.svg").write_text(card(*p))

print(f"generated: {len(list(ASSETS.glob('*.svg')))} animated SVG files -> {ASSETS}")
