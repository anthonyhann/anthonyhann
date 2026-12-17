#!/usr/bin/env python3
"""gen_assets.py v3 — anthonyhann 主页 SVG 资产（深查 Vincentwei1021 后的精修版）

v3 相对 v2 的关键修正（逐条来自参考方解剖结论）：
1. 底色从蓝黑改为中性暖黑 #121417，文字用暖米白 #F4F1E8（参考方实测色值）
2. 金色提到饱和位 #F2CF1D，辅助彩色（紫/珊瑚/蓝）只做 10px 方块级别的点缀
3. header 改双区结构：左身份区 + 竖发丝线 + 右宣言区，附项目索引走马灯（nav 分段跳转）
4. 背景加质感：header 细网格 pattern，footer 星野 dot 闪烁（3.6s ease-in-out 错峰）
5. footer 加金色药丸 CTA（X FOLLOW），线框地球徽记
6. 英文行用衬线斜体（Georgia）制造字面层次；小标签用等宽字体
7. 动效词汇扩充：sw/mer/cur/pul + nav（分段跳转 8s）+ dot（星光 3.6s）
8. 去掉 v2 的外圈描边（参考方不用边框，靠网格与留白撑质感）
"""
import base64
import os
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

# ---- 色板（参考方实测） ----
INK = "#121417"       # 暖黑底
INK2 = "#16181B"      # 暖黑渐变亮端
CREAM = "#F4F1E8"     # 暖米白主文字
GOLD = "#F2CF1D"      # 主强调金（饱和）
GOLDDIM = "#D4B064"   # 暗金
MUTED = "#A7ADB6"     # 冷灰辅助文字
PURPLE = "#9A86FF"    # 点缀（仅小方块）
CORAL = "#FF6B4F"     # 点缀（仅小方块）
BLUE = "#4F78EE"      # 点缀（仅小方块）
CYAN = "#56C8F5"      # 卡片级项目强调色（保留项目身份）
HAIR = "rgba(201,204,210,.40)"   # 深底发丝线
HAIR_L = "rgba(27,39,51,.35)"    # 浅底发丝线

F = "-apple-system,'PingFang SC','Hiragino Sans GB','Microsoft YaHei','Noto Sans CJK SC',sans-serif"
FSER = "Georgia,'Times New Roman','Songti SC',serif"
FMONO = "'SFMono-Regular',Menlo,Consolas,'Liberation Mono',monospace"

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

# 参考方新增词汇：项目索引分段跳转（8s 一轮，4 站位瞬移）
NAV = """@keyframes nav{0%,24.99%{transform:translateX(0)}25%,49.99%{transform:translateX(150px)}50%,74.99%{transform:translateX(300px)}75%,99.99%{transform:translateX(450px)}}
.nav{animation:nav 8s linear infinite}"""

# 参考方新增词汇：星光闪烁（3.6s ease-in-out，三组错峰）
DOT = """@keyframes dot{0%,100%{opacity:.15}50%{opacity:.9}}
.dot{animation:dot 3.6s ease-in-out infinite}.d2{animation-delay:-1.2s}.d3{animation-delay:-2.4s}"""


def b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


def optional_b64(env_name: str, relative: str) -> str:
    path = Path(os.environ.get(env_name, ROOT.parent / relative))
    return b64(path) if path.exists() else ""


IMG_TOKEN_PILOT = optional_b64("TOKEN_PILOT_CARD", "../token-pilot/assets/card.png")
IMG_AGENT_MESH = optional_b64("AGENT_MESH_GIF", "../agent-mesh/docs/assets/dag-demo.gif")
IMG_CHINESE_HISTORY = optional_b64("CHINESE_HISTORY_CARD", "../chinese-history/docs/assets/hero.png")


def image_or_motif(payload: str, bg: str, fit: str, fallback: str):
    return ("img", payload, bg, fit) if payload else ("motif", fallback, None, None)


def emblem(cx: float, cy: float, color: str) -> str:
    """中央徽记：圆 + 横杠 + 3 层错峰呼吸环"""
    return f'''<g fill="none" stroke="{color}" stroke-width="2"><circle cx="{cx}" cy="{cy}" r="11"/><path d="M{cx-11} {cy}H{cx+11}"/></g>
<g fill="none" stroke="{color}" stroke-width="1.4"><ellipse class="mer" vector-effect="non-scaling-stroke" cx="{cx}" cy="{cy}" rx="11" ry="11"/><ellipse class="mer m2" vector-effect="non-scaling-stroke" cx="{cx}" cy="{cy}" rx="11" ry="11"/><ellipse class="mer m3" vector-effect="non-scaling-stroke" cx="{cx}" cy="{cy}" rx="11" ry="11"/></g>'''


def grid_pattern(gid: str, light: bool) -> str:
    """参考方 header 同款细网格质感"""
    line = "rgba(18,20,23,.055)" if light else "rgba(255,255,255,.045)"
    return f'<pattern id="{gid}" width="46" height="46" patternUnits="userSpaceOnUse"><path d="M46 0H0V46" fill="none" stroke="{line}" stroke-width="1"/></pattern>'


def header(light: bool) -> str:
    bg1, bg2 = ("#F7F6F2", "#EFEDE6") if light else (INK2, INK)
    t1 = "#1B2733" if light else CREAM
    t2 = "#5A6572" if light else MUTED
    a1 = "#B8860B" if light else GOLD
    cur_c = "#B8860B" if light else GOLD
    hair = HAIR_L if light else "rgba(255,255,255,.12)"
    # 项目索引：站位间距 150px，下划线宽 96
    idx = [("01", "MESH", a1), ("02", "STUDIO", BLUE), ("03", "SKILLS", PURPLE), ("04", "DATA", CORAL)]
    ix, iy = 544, 182
    squares = ""
    for i, (num, name, c) in enumerate(idx):
        x = ix + 150 * i
        squares += f'<rect x="{x}" y="{iy-11}" width="10" height="10" rx="2" fill="{c}"/>'
        squares += f'<text x="{x+20}" y="{iy-1}" font-family="{FMONO}" font-size="15" letter-spacing="1" fill="{t1}">{num} {name}</text>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1300" height="240" viewBox="0 0 1300 240" font-family="{F}">
<style>
{SWEEP}
{MER}
{CUR}
{NAV}
{REDUCED}
</style>
<defs>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/></linearGradient>
{grid_pattern("grid", light)}
<linearGradient id="swg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{a1}" stop-opacity="0"/><stop offset=".5" stop-color="{a1}"/><stop offset="1" stop-color="{a1}" stop-opacity="0"/></linearGradient>
<clipPath id="ul"><rect x="64" y="164" width="420" height="6"/></clipPath>
</defs>
<rect width="1300" height="240" rx="14" fill="url(#g)"/>
<rect width="1300" height="240" rx="14" fill="url(#grid)"/>
<!-- 左：身份区 -->
<text x="64" y="102" font-size="54" font-weight="900" fill="{t1}">Anthony</text>
<text x="66" y="136" font-family="{FMONO}" font-size="17" fill="{t2}">@anthonyhann</text>
<text x="64" y="216" font-family="{FMONO}" font-size="13" letter-spacing="4" fill="{t2}">BUILD IN PUBLIC · AGENT + VIDEO TOOLS</text>
<!-- 中：竖发丝线 -->
<rect x="500" y="40" width="1" height="160" fill="{hair}"/>
<!-- 右：宣言区 -->
<text x="544" y="94" font-size="30" font-weight="800" fill="{t1}">让 Agent，自己干活。</text>
<rect class="cur" x="878" y="68" width="11" height="28" rx="1.5" fill="{cur_c}"/>
<text x="546" y="132" font-family="{FSER}" font-style="italic" font-size="19" fill="{t2}">Build in public, ship agents and films.</text>
<!-- 右：项目索引走马灯（nav 8s 分段跳转） -->
{squares}
<g clip-path="url(#ul)"><rect class="sw" x="-260" y="166" width="240" height="3" rx="1.5" fill="url(#swg)"/></g>
<path d="M544 167H964" stroke="{hair}" stroke-width="1.2"/>
<rect class="nav" x="544" y="194" width="96" height="4" rx="2" fill="{a1}"/>
</svg>'''


def divider(light: bool) -> str:
    a1 = "#B8860B" if light else GOLD
    hair = HAIR_L if light else HAIR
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
<path d="M0 22H616M684 22H1300" stroke="{hair}" stroke-width="1.5"/>
<g clip-path="url(#ln)"><rect class="sw" x="-320" y="20.5" width="320" height="3" rx="1.5" fill="url(#dg)"/></g>
<circle cx="622" cy="22" r="2.2" fill="{hair}"/><circle cx="678" cy="22" r="2.2" fill="{hair}"/>
{emblem(650, 22, a1)}
</svg>'''


def starfield(w: int, h: int, n: int = 38) -> str:
    """确定性星野：金/白/灰三色小点，三组错峰闪烁"""
    rng = random.Random(7)
    out = []
    colors = [GOLD, "#F4F1E8", "#C9CCD2"]
    for i in range(n):
        x = rng.uniform(16, w - 16)
        y = rng.uniform(12, h - 12)
        r = rng.choice([1.0, 1.3, 1.6, 2.0, 2.4])
        c = rng.choice(colors)
        cls = rng.choice(["dot", "dot d2", "dot d3"])
        op = rng.uniform(.5, .95)
        out.append(f'<circle class="{cls}" cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{c}" opacity="{op:.2f}"/>')
    return "\n".join(out)


def globe(cx: float, cy: float, color: str) -> str:
    """线框地球徽记 + 一层呼吸环"""
    return f'''<g fill="none" stroke="{color}" stroke-width="2.4">
<circle cx="{cx}" cy="{cy}" r="26"/>
<ellipse cx="{cx}" cy="{cy}" rx="11.5" ry="26"/>
<path d="M{cx-26} {cy}H{cx+26}"/>
<path d="M{cx-22.5} {cy-13}Q{cx} {cy-3} {cx+22.5} {cy-13}"/>
<path d="M{cx-22.5} {cy+13}Q{cx} {cy+3} {cx+22.5} {cy+13}"/>
</g>
<ellipse class="mer" vector-effect="non-scaling-stroke" cx="{cx}" cy="{cy}" rx="26" ry="26" fill="none" stroke="{color}" stroke-width="1.2"/>'''


def footer(light: bool) -> str:
    bg1, bg2 = ("#F7F6F2", "#EFEDE6") if light else (INK2, INK)
    t1 = "#1B2733" if light else CREAM
    t2 = "#5A6572" if light else MUTED
    a1 = "#B8860B" if light else GOLD
    pill_text = "#FFFFFF" if light else INK
    stars = "" if light else starfield(1300, 180)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1300" height="180" viewBox="0 0 1300 180" font-family="{F}">
<style>
{MER}
{CUR}
{DOT}
{REDUCED}
</style>
<defs><linearGradient id="fg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/></linearGradient></defs>
<rect width="1300" height="180" rx="14" fill="url(#fg)"/>
{stars}
{globe(96, 90, a1)}
<text x="160" y="84" font-size="26" font-weight="700" fill="{t1}">觉得有用的话，一颗 <tspan fill="{a1}">star</tspan> 就是对我最大的鼓励 ⭐</text>
<text x="162" y="120" font-family="{FSER}" font-style="italic" font-size="17" fill="{t2}">If something here sparks an idea, a star means a lot. Thanks for stopping by.</text>
<!-- 金色药丸 CTA：X FOLLOW -->
<rect x="1008" y="66" width="232" height="46" rx="23" fill="{a1}"/>
<path d="M1030 80l16 16M1046 80l-16 16" stroke="{pill_text}" stroke-width="2.5" stroke-linecap="round"/>
<text x="1058" y="95" font-family="{FMONO}" font-size="13" font-weight="700" letter-spacing="0.5" fill="{pill_text}">FOLLOW · @AnthonyHan_</text>
</svg>'''


# (repo, emoji, accent, 钩子CN, 钩子EN, chips, 图或母题)
PROJECTS = [
    ("agent-mesh", "🕸️", GOLD, "一群 Agent，像团队一样干活。", "One mesh of agents, working like a team.",
     ["8 engines", "DAG", "TUI board"], image_or_motif(f"data:image/gif;base64,{IMG_AGENT_MESH}" if IMG_AGENT_MESH else "", "#F7F9FB", "xMidYMid meet", "graph")),
    ("openstudio", "🎬", CYAN, "一条片，从脚本长成工程。", "One film grows from script to editable project.",
     ["human+agent", "5 covers", "G0–G8"], ("motif", "film", None, None)),
    ("vibe-motion-model", "🎞️", GOLD, "可跑的动效白模库，不是截图箱。", "Runnable motion white models, not screenshots.",
     ["352 white models", "541 teardowns", "278 terms"], ("motif", "motion", None, None)),
    ("skill-creator", "⚒️", GOLD, "一句模糊的话，长成能干的 skill。", "A vague sentence grows into a working skill.",
     ["P1–P5", "evidence gates", "validators"], ("motif", "pipeline", None, None)),
    ("skill-eval-optimizer", "📈", CYAN, "skill 也能像模型一样训练。", "Train your skills like a model.",
     ["8-dim scoring", "hill-climb", "git ratchet"], ("motif", "climb", None, None)),
    ("knowledge-wiki", "📚", GOLD, "知识是编译出来的，不是存出来的。", "Knowledge is compiled, not just stored.",
     ["12 templates", "14-step intake", "3-tier trust"], ("motif", "graph", None, None)),
    ("token-pilot", "🧾", CYAN, "AI 账单，一抬头就看见。", "Every AI bill, right where you can see it.",
     ["local-only", "menubar", "zero upload"], image_or_motif(f"data:image/png;base64,{IMG_TOKEN_PILOT}" if IMG_TOKEN_PILOT else "", "#F7F9FB", "xMidYMid slice", "graph")),
    ("chinese-history", "🏯", GOLD, "3327 件文物，件件可溯源。", "3,327 artifacts, every one traceable.",
     ["4497 entities", "sources mandatory", "CC0"], image_or_motif(f"data:image/png;base64,{IMG_CHINESE_HISTORY}" if IMG_CHINESE_HISTORY else "", "#0F1D2E", "xMidYMid slice", "graph")),
]


def motif(kind: str, x: int, y: int, w: int, h: int, a1: str, a2: str) -> str:
    """生成式动画母题：用项目语义图形替代截图"""
    cx, cy = x + w // 2, y + h // 2
    if kind == "film":
        s = f'''<g class="pul p3"><rect x="{cx-150}" y="{cy-95}" width="300" height="190" rx="12" fill="none" stroke="{a2}" stroke-opacity=".5" stroke-width="1.5"/></g>
<g class="pul p2"><rect x="{cx-120}" y="{cy-75}" width="240" height="150" rx="10" fill="none" stroke="{a2}" stroke-opacity=".75" stroke-width="1.5"/></g>
<rect x="{cx-90}" y="{cy-55}" width="180" height="110" rx="8" fill="none" stroke="{a1}" stroke-width="2"/>
<path d="M{cx-14} {cy-22}L{cx+22} {cy}L{cx-14} {cy+22}Z" fill="{a1}"/>'''
    elif kind == "motion":
        # Spring curve + 3-track deterministic motion timeline (matches vibe-motion-model identity)
        s = f'''<g stroke="{a2}" stroke-opacity=".22" stroke-width="1">
<line x1="{x+32}" y1="{y+48}" x2="{x+w-32}" y2="{y+48}"/><line x1="{x+32}" y1="{y+108}" x2="{x+w-32}" y2="{y+108}"/><line x1="{x+32}" y1="{y+168}" x2="{x+w-32}" y2="{y+168}"/>
</g>
<path d="M{x+40} {y+112} C{x+92} {y+112} {x+112} {y+48} {x+164} {y+56} C{x+204} {y+62} {x+224} {y+92} {x+266} {y+78} C{x+314} {y+63} {x+356} {y+78} {x+w-44} {y+74}" fill="none" stroke="{a1}" stroke-width="2.6" stroke-linecap="round"/>
<circle class="pul" cx="{x+164}" cy="{y+56}" r="6" fill="{a1}"/>
<circle class="pul p2" cx="{x+266}" cy="{y+78}" r="5" fill="{a2}"/>
<rect x="{x+40}" y="{y+142}" width="128" height="16" rx="5" fill="{a1}" fill-opacity=".9"/>
<rect x="{x+178}" y="{y+142}" width="164" height="16" rx="5" fill="{a2}" fill-opacity=".85"/>
<rect x="{x+352}" y="{y+142}" width="124" height="16" rx="5" fill="{a1}" fill-opacity=".45"/>
<rect x="{x+40}" y="{y+172}" width="196" height="13" rx="4" fill="#233344"/>
<rect class="pul p3" x="{x+246}" y="{y+172}" width="120" height="13" rx="4" fill="{a2}" fill-opacity=".5"/>
<rect x="{x+376}" y="{y+172}" width="100" height="13" rx="4" fill="#233344"/>
<text x="{x+40}" y="{y+218}" font-family="{FMONO}" font-size="13" fill="{MUTED}">preview.html · 0 external links · 6/6 hash proof</text>'''
    elif kind == "pipeline":
        pts = [(cx-160, cy), (cx-55, cy), (cx+55, cy), (cx+160, cy)]
        s = f'<path d="M{pts[0][0]} {cy}H{pts[3][0]}" stroke="{a2}" stroke-opacity=".5" stroke-width="1.5" stroke-dasharray="6 8"/>'
        for i, (px, py) in enumerate(pts):
            fill = a1 if i in (0, 3) else "none"
            s += f'<circle cx="{px}" cy="{py}" r="13" fill="{fill}" stroke="{a1}" stroke-width="2"/>'
        s += f'<g class="pul"><path d="M{cx-14} {cy+42}h28M{cx-7} {cy+49}l7 7 7-7" stroke="{a1}" stroke-width="2" fill="none"/></g>'
    elif kind == "climb":
        s = f'''<path d="M{cx-180} {cy+70}L{cx-90} {cy+20}L{cx-10} {cy+45}L{cx+80} {cy-30}L{cx+180} {cy-70}" stroke="{a1}" stroke-width="2.5" fill="none"/>
<path d="M{cx+80} {cy-30}L{cx+180} {cy-70}" stroke="{a2}" stroke-opacity=".6" stroke-width="2" fill="none" stroke-dasharray="5 7"/>
<circle class="pul p2" cx="{cx+180}" cy="{cy-70}" r="6" fill="{a1}"/>
<g class="pul p3"><circle cx="{cx-90}" cy="{cy+20}" r="4" fill="{a2}"/><circle cx="{cx-10}" cy="{cy+45}" r="4" fill="{a2}"/><circle cx="{cx-180}" cy="{cy+70}" r="4" fill="{a2}"/></g>'''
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
    bg2, bg1 = INK2, INK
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
<text x="56" y="132" font-size="38" font-weight="800" fill="{CREAM}">{cn}</text>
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
IMAGE_BACKED = {"token-pilot": IMG_TOKEN_PILOT, "agent-mesh": IMG_AGENT_MESH, "chinese-history": IMG_CHINESE_HISTORY}
for p in PROJECTS:
    out_svg = ASSETS / f"card-{p[0]}.svg"
    if p[0] in IMAGE_BACKED and not IMAGE_BACKED[p[0]] and out_svg.exists():
        continue
    out_svg.write_text(card(*p))

total = sum(f.stat().st_size for f in ASSETS.glob("*.svg"))
print(f"generated: {len(list(ASSETS.glob('*.svg')))} files, total {total/1024:.0f} KB")
