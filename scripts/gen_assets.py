#!/usr/bin/env python3
"""gen_assets.py v2 — anthonyhann 主页 SVG 资产（参考 Vincentwei1021 DNA 重构）

蒸馏的参考方标准：
1. divider = 断开的细线 + 中央徽记 + 3 层错峰呼吸圆环 + 沿线扫光（clip 限位）
2. card = 左文案右真实截图（base64 内嵌，rounded clip + hairline 边框）+ 底部扫光
3. 无图项目用生成式动画母题（节点图/胶片框/爬升折线/图谱）
4. 动效词汇表：sw 扫光 / mer 呼吸环 / cur 光标；一律附 prefers-reduced-motion 降级
5. hairline 1-1.5px、低饱和辅助色、emoji 只出现在项目名行
"""
import base64
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
ASSETS.mkdir(exist_ok=True)

# ---- 色板 ----
NAVY_2 = "#16283E"
NAVY = "#0A1522"
GOLD = "#E8B33C"
CYAN = "#56C8F5"
TEXT = "#E9EEF4"
MUTED = "#93A4B5"
HAIR = "rgba(147,164,181,.42)"

F = "-apple-system,'PingFang SC','Hiragino Sans GB','Microsoft YaHei','Noto Sans CJK SC',sans-serif"

REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"

SWEEP = """@keyframes sw{0%{transform:translateX(0)}70%,100%{transform:translateX(520px)}}
.sw{animation:sw 4.5s cubic-bezier(.45,0,.25,1) infinite}"""

MER = """@keyframes mer{0%,100%{transform:scaleX(.02)}12.5%,87.5%{transform:scaleX(.38)}25%,75%{transform:scaleX(.71)}37.5%,62.5%{transform:scaleX(.92)}50%{transform:scaleX(1)}}
.mer{transform-box:fill-box;transform-origin:center;animation:mer 4.5s linear infinite}
.m2{animation-delay:-1.5s}.m3{animation-delay:-3s}"""

CUR = """@keyframes cur{0%,49.9%{opacity:1}50%,100%{opacity:0}}
.cur{animation:cur 1.1s steps(1) infinite}"""

PULSE = """@keyframes pul{0%,100%{opacity:.35}50%{opacity:1}}
.pul{animation:pul 3s ease-in-out infinite}.p2{animation-delay:-1s}.p3{animation-delay:-2s}"""


def b64(path: str) -> str:
    return base64.b64encode(Path(path).read_bytes()).decode()


IMG_TOKEN_PILOT = b64("/tmp/tp-card.png")
IMG_AGENT_MESH = b64("/Users/hanqiang/www/github/agent-mesh/docs/assets/dag-demo.gif")
IMG_CHINESE_HISTORY = b64("/tmp/ch-card.png")


def emblem(cx: float, cy: float, color: str) -> str:
    """中央徽记：圆 + 横杠 + 3 层错峰呼吸环（参考方 mer 动效）"""
    return f'''<g fill="none" stroke="{color}" stroke-width="2"><circle cx="{cx}" cy="{cy}" r="11"/><path d="M{cx-11} {cy}H{cx+11}"/></g>
<g fill="none" stroke="{color}" stroke-width="1.4"><ellipse class="mer" vector-effect="non-scaling-stroke" cx="{cx}" cy="{cy}" rx="11" ry="11"/><ellipse class="mer m2" vector-effect="non-scaling-stroke" cx="{cx}" cy="{cy}" rx="11" ry="11"/><ellipse class="mer m3" vector-effect="non-scaling-stroke" cx="{cx}" cy="{cy}" rx="11" ry="11"/></g>'''


def header(light: bool) -> str:
    bg1, bg2 = ("#F6F8FA", "#E9EEF3") if light else (NAVY_2, NAVY)
    t1 = "#1B2733" if light else TEXT
    t2 = "#4A5A6A" if light else MUTED
    a1, a2 = ("#B8860B", "#1F6FA8") if light else (GOLD, CYAN)
    hair = "rgba(27,39,51,.35)" if light else HAIR
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1300" height="220" viewBox="0 0 1300 220" font-family="{F}">
<style>
{SWEEP}
{MER}
{CUR}
{REDUCED}
</style>
<defs>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/></linearGradient>
<linearGradient id="swg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{a1}" stop-opacity="0"/><stop offset=".5" stop-color="{a1}"/><stop offset="1" stop-color="{a1}" stop-opacity="0"/></linearGradient>
<clipPath id="ul"><rect x="56" y="150" width="520" height="6"/></clipPath>
</defs>
<rect width="1300" height="220" rx="14" fill="url(#g)"/>
<rect x="0" y="0" width="1300" height="220" rx="14" fill="none" stroke="{a1}" stroke-opacity="0.3" stroke-width="1.5"/>
<!-- 右侧节点图母题：5 节点 + 连线 + 中心呼吸环 -->
<g stroke="{hair}" stroke-width="1.2">
<line x1="1080" y1="70" x2="1170" y2="120"/><line x1="1170" y1="120" x2="1100" y2="180"/><line x1="1170" y1="120" x2="1250" y2="70"/><line x1="1100" y1="180" x2="1230" y2="170"/><line x1="1230" y1="170" x2="1170" y2="120"/>
</g>
<circle cx="1080" cy="70" r="5" fill="{a2}" opacity=".8"/><circle cx="1250" cy="70" r="5" fill="{a1}" opacity=".7"/><circle cx="1100" cy="180" r="5" fill="{a1}" opacity=".7"/><circle cx="1230" cy="170" r="5" fill="{a2}" opacity=".8"/>
<circle cx="1170" cy="120" r="7" fill="{a1}"/>
{emblem(1170, 120, a1).split(chr(10))[1]}
<text x="56" y="64" font-size="20" font-weight="600" fill="{t2}" letter-spacing="6">ANTHONY · BUILD IN PUBLIC<tspan class="cur" fill="{a1}">_</tspan></text>
<text x="56" y="134" font-size="40" font-weight="800" fill="{t1}">为 AI Agent 造工具<tspan fill="{a1}"> —— </tspan>编排 · 技能 · 本地数据</text>
<g clip-path="url(#ul)"><rect class="sw" x="-260" y="152" width="260" height="3" rx="1.5" fill="url(#swg)"/></g>
<path d="M56 153H576" stroke="{hair}" stroke-width="1.5"/>
<text x="56" y="188" font-size="20" fill="{t2}">Building tools for AI agents: orchestration · skills · local data.</text>
</svg>'''


def divider(light: bool) -> str:
    a1 = ("#B8860B",) if light else (GOLD,)
    a1 = a1[0]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1300" height="44" viewBox="0 0 1300 44" font-family="{F}">
<style>
{SWEEP}
{MER}
{REDUCED}
</style>
<defs>
<linearGradient id="dg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{a1}" stop-opacity="0"/><stop offset=".5" stop-color="{a1}"/><stop offset="1" stop-color="{a1}" stop-opacity="0"/></linearGradient>
<clipPath id="ln"><rect x="0" y="19" width="616" height="6"/><rect x="684" y="19" width="616" height="6"/></clipPath>
</defs>
<path d="M0 22H616M684 22H1300" stroke="{HAIR}" stroke-width="1.5"/>
<g clip-path="url(#ln)"><rect class="sw" x="-320" y="20.5" width="320" height="3" rx="1.5" fill="url(#dg)"/></g>
<circle cx="622" cy="22" r="2.2" fill="{HAIR}"/><circle cx="678" cy="22" r="2.2" fill="{HAIR}"/>
{emblem(650, 22, a1)}
</svg>'''


def footer(light: bool) -> str:
    bg1, bg2 = ("#F6F8FA", "#E9EEF3") if light else (NAVY_2, NAVY)
    t1 = "#1B2733" if light else TEXT
    t2 = "#4A5A6A" if light else MUTED
    a1 = "#B8860B" if light else GOLD
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1300" height="170" viewBox="0 0 1300 170" font-family="{F}">
<style>
{MER}
{CUR}
{REDUCED}
</style>
<defs><linearGradient id="fg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/></linearGradient></defs>
<rect width="1300" height="170" rx="14" fill="url(#fg)"/>
<rect x="0" y="0" width="1300" height="170" rx="14" fill="none" stroke="{a1}" stroke-opacity="0.3" stroke-width="1.5"/>
<text x="650" y="70" text-anchor="middle" font-size="28" font-weight="700" fill="{t1}">觉得有用的话，一颗 <tspan class="cur" fill="{a1}">star</tspan> 就是对我最大的鼓励 ⭐</text>
<text x="650" y="108" text-anchor="middle" font-size="19" fill="{t2}">If something here sparks an idea, a star means a lot. Thanks for stopping by.</text>
{emblem(650, 140, a1).replace('r="11"', 'r="7"').replace('rx="11"', 'rx="7"')}
</svg>'''


# (repo, emoji, accent, 钩子CN, 钩子EN, chips, 图或母题)
PROJECTS = [
    ("agent-mesh", "🕸️", GOLD, "一群 Agent，像团队一样干活。", "One mesh of agents, working like a team.",
     ["8 engines", "DAG", "TUI board"], ("img", f"data:image/gif;base64,{IMG_AGENT_MESH}", "#F7F9FB", "xMidYMid meet")),
    ("motion-director", "🎬", CYAN, "视频是算出来的，不是抽出来的。", "Video is computed, not sampled.",
     ["spec-driven", "deterministic", "NLE"], ("motif", "film", None, None)),
    ("skill-creator", "⚒️", GOLD, "一句模糊的话，长成能干的 skill。", "A vague sentence grows into a working skill.",
     ["P1–P5", "evidence gates", "validators"], ("motif", "pipeline", None, None)),
    ("skill-eval-optimizer", "📈", CYAN, "skill 也能像模型一样训练。", "Train your skills like a model.",
     ["8-dim scoring", "hill-climb", "git ratchet"], ("motif", "climb", None, None)),
    ("knowledge-wiki", "📚", GOLD, "知识是编译出来的，不是存出来的。", "Knowledge is compiled, not just stored.",
     ["12 templates", "14-step intake", "3-tier trust"], ("motif", "graph", None, None)),
    ("token-pilot", "🧾", CYAN, "AI 账单，一抬头就看见。", "Every AI bill, right where you can see it.",
     ["local-only", "menubar", "zero upload"], ("img", f"data:image/png;base64,{IMG_TOKEN_PILOT}", "#F7F9FB", "xMidYMid slice")),
    ("chinese-history", "🏯", GOLD, "3327 件文物，件件可溯源。", "3,327 artifacts, every one traceable.",
     ["4497 entities", "sources mandatory", "CC0"], ("img", f"data:image/png;base64,{IMG_CHINESE_HISTORY}", "#0F1D2E", "xMidYMid slice")),
]


def motif(kind: str, x: int, y: int, w: int, h: int, a1: str, a2: str) -> str:
    """生成式动画母题：用项目语义图形替代截图"""
    cx, cy = x + w // 2, y + h // 2
    if kind == "film":
        # 胶片帧堆叠 + 播放键
        s = f'''<g class="pul p3"><rect x="{cx-150}" y="{cy-95}" width="300" height="190" rx="12" fill="none" stroke="{a2}" stroke-opacity=".5" stroke-width="1.5"/></g>
<g class="pul p2"><rect x="{cx-120}" y="{cy-75}" width="240" height="150" rx="10" fill="none" stroke="{a2}" stroke-opacity=".75" stroke-width="1.5"/></g>
<rect x="{cx-90}" y="{cy-55}" width="180" height="110" rx="8" fill="none" stroke="{a1}" stroke-width="2"/>
<path d="M{cx-14} {cy-22}L{cx+22} {cy}L{cx-14} {cy+22}Z" fill="{a1}"/>'''
    elif kind == "pipeline":
        # 四节点流水线 + 门禁刻度
        pts = [(cx-160, cy), (cx-55, cy), (cx+55, cy), (cx+160, cy)]
        s = f'<path d="M{pts[0][0]} {cy}H{pts[3][0]}" stroke="{a2}" stroke-opacity=".5" stroke-width="1.5" stroke-dasharray="6 8"/>'
        for i, (px, py) in enumerate(pts):
            fill = a1 if i in (0, 3) else "none"
            s += f'<circle cx="{px}" cy="{py}" r="13" fill="{fill}" stroke="{a1}" stroke-width="2"/>'
        s += f'<g class="pul"><path d="M{cx-14} {cy+42}h28M{cx-7} {cy+49}l7 7 7-7" stroke="{a1}" stroke-width="2" fill="none"/></g>'
        s = s
    elif kind == "climb":
        # 爬升折线 + 峰值星标
        s = f'''<path d="M{cx-180} {cy+70}L{cx-90} {cy+20}L{cx-10} {cy+45}L{cx+80} {cy-30}L{cx+180} {cy-70}" stroke="{a1}" stroke-width="2.5" fill="none"/>
<path d="M{cx+80} {cy-30}L{cx+180} {cy-70}" stroke="{a2}" stroke-opacity=".6" stroke-width="2" fill="none" stroke-dasharray="5 7"/>
<circle class="pul p2" cx="{cx+180}" cy="{cy-70}" r="6" fill="{a1}"/>
<g class="pul p3"><path d="M{cx-90} {cy+20}l0-0" stroke="{a2}"/><circle cx="{cx-90}" cy="{cy+20}" r="4" fill="{a2}"/><circle cx="{cx-10}" cy="{cy+45}" r="4" fill="{a2}"/><circle cx="{cx-180}" cy="{cy+70}" r="4" fill="{a2}"/></g>'''
    else:  # graph 知识图谱
        s = f'''<g stroke="{a2}" stroke-opacity=".55" stroke-width="1.3">
<line x1="{cx}" y1="{cy}" x2="{cx-120}" y2="{cy-60}"/><line x1="{cx}" y1="{cy}" x2="{cx+110}" y2="{cy-75}"/><line x1="{cx}" y1="{cy}" x2="{cx-90}" y2="{cy+65}"/><line x1="{cx}" y1="{cy}" x2="{cx+130}" y2="{cy+55}"/><line x1="{cx-120}" y1="{cy-60}" x2="{cx+110}" y2="{cy-75}"/><line x1="{cx-90}" y1="{cy+65}" x2="{cx+130}" y2="{cy+55}"/>
</g>
<g class="pul"><circle cx="{cx}" cy="{cy}" r="14" fill="{a1}"/></g>
<circle class="pul p2" cx="{cx-120}" cy="{cy-60}" r="9" fill="none" stroke="{a2}" stroke-width="2"/>
<circle class="pul p3" cx="{cx+110}" cy="{cy-75}" r="9" fill="none" stroke="{a1}" stroke-width="2"/>
<circle cx="{cx-90}" cy="{cy+65}" r="7" fill="{a2}" opacity=".8"/><circle cx="{cx+130}" cy="{cy+55}" r="7" fill="{a1}" opacity=".8"/>'''
    return s


def chip_row(chips, x: int, y: int, a1: str) -> str:
    out, cx = [], x
    for c in chips:
        w = 8.6 * len(c) + 30
        out.append(f'<rect x="{cx}" y="{y-24}" width="{w:.0f}" height="30" rx="15" fill="none" stroke="{a1}" stroke-opacity=".45" stroke-width="1.2"/>')
        out.append(f'<text x="{cx + w/2:.0f}" y="{y-3}" text-anchor="middle" font-size="16" fill="{MUTED}">{c}</text>')
        cx += w + 14
    return "\n".join(out)


def card(repo, emoji, accent, cn, en, chips, visual) -> str:
    bg2, bg1 = NAVY_2, NAVY
    px, py, pw, ph = 720, 32, 524, 256   # 右侧图/母题面板
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1300" height="320" viewBox="0 0 1300 320" font-family="{F}">
<style>
{SWEEP}
{MER}
{PULSE}
{REDUCED}
</style>
<defs>
<linearGradient id="c-{repo}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg2}"/><stop offset="1" stop-color="{bg1}"/></linearGradient>
<linearGradient id="sw-{repo}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{accent}" stop-opacity="0"/><stop offset=".5" stop-color="{accent}"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></linearGradient>
<clipPath id="panel-{repo}"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="14"/></clipPath>
<clipPath id="bl-{repo}"><rect x="0" y="286" width="676" height="6"/></clipPath>
</defs>
<rect width="1300" height="320" rx="16" fill="url(#c-{repo})"/>
<rect x="0" y="0" width="6" height="320" rx="3" fill="{accent}"/>
<text x="56" y="62" font-size="24" font-weight="700" fill="{accent}">{emoji} {repo}</text>
<text x="56" y="132" font-size="38" font-weight="800" fill="{TEXT}">{cn}</text>
<text x="56" y="176" font-size="20" fill="{MUTED}">{en}</text>
{chip_row(chips, 56, 252, accent)}
<path d="M56 289H676" stroke="{HAIR}" stroke-width="1.2"/>
<g clip-path="url(#bl-{repo})"><rect class="sw" x="-320" y="287.5" width="320" height="3" rx="1.5" fill="url(#sw-{repo})"/></g>
<g clip-path="url(#panel-{repo})">
<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="{visual[2] or '#0F1D2E'}"/>
{"</g>" if visual[0] == "motif" else ""}
{motif(visual[1], px, py, pw, ph, accent, CYAN) if visual[0] == "motif" else f'<image href="{visual[1]}" x="{px}" y="{py}" width="{pw}" height="{ph}" preserveAspectRatio="{visual[3]}"/>'}
{"<g>" if visual[0] == "motif" else ""}
</g>
<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="14" fill="none" stroke="{accent}" stroke-opacity=".4" stroke-width="1.5"/>
</svg>'''


for light in (False, True):
    suffix = "light" if light else "dark"
    (ASSETS / f"header-{suffix}.svg").write_text(header(light))
    (ASSETS / f"divider-{suffix}.svg").write_text(divider(light))
    (ASSETS / f"footer-{suffix}.svg").write_text(footer(light))
for p in PROJECTS:
    (ASSETS / f"card-{p[0]}.svg").write_text(card(*p))

total = sum(f.stat().st_size for f in ASSETS.glob("*.svg"))
print(f"generated: {len(list(ASSETS.glob('*.svg')))} files, total {total/1024:.0f} KB")
