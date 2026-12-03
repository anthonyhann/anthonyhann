#!/usr/bin/env python3
"""mp_autoreply.py — 用 WeixinMpProfile 会话配置公众号关键词自动回复（进群）

用法：
  python3 mp_autoreply.py explore            # 打开自动回复页，dump 文本+截图
  python3 mp_autoreply.py configure          # 全自动配置：规则「进群」→ 关键词「进群」→ 图片回复
"""
import fcntl
import re
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

PROFILE_BASE = Path.home() / ".easel-browser-profiles"
MP_HOME = "https://mp.weixin.qq.com/"
REPLY_URL = "https://mp.weixin.qq.com/misc/appmsgtemplate?action=modal_reply&lang=zh_CN"
GROUP_QR = Path(__file__).resolve().parent.parent / "assets" / "wechat-group-qrcode.jpg"
OUT = Path(tempfile.gettempdir()) / "mp-ar"
OUT.mkdir(exist_ok=True)
LAUNCH_ARGS = ["--disable-blink-features=AutomationControlled", "--no-first-run"]


def lock_profile(prof: Path):
    prof.mkdir(parents=True, exist_ok=True)
    fh = open(prof / ".profile.lock", "w")
    fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
    return fh


def launch(p, headed=False):
    prof = PROFILE_BASE / "WeixinMpProfile"
    fh = lock_profile(prof)
    kw = dict(headless=not headed, locale="zh-CN", args=LAUNCH_ARGS,
              viewport={"width": 1440, "height": 900})
    ctx = p.chromium.launch_persistent_context(str(prof), **kw)
    return ctx, fh


def login_check(page):
    page.goto(MP_HOME, wait_until="commit", timeout=60000)
    page.wait_for_timeout(4000)
    body = page.inner_text("body")
    return "登录" not in body[:200] or "公众号" in body and "扫码" not in body[:300]


def explore():
    with sync_playwright() as p:
        ctx, fh = launch(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            page.on("console", lambda m: print("[console]", m.type, m.text[:120]) if m.type in ("error", "warning") else None)
            page.goto(MP_HOME, wait_until="commit", timeout=60000)
            page.wait_for_timeout(8000)
            print("URL:", page.url)
            print("TITLE:", page.title())
            body = page.inner_text("body")
            print("==== BODY (first 800) ====")
            print(body[:800])
            page.screenshot(path=str(OUT / "home.png"))
            # 找所有含关键字的链接/菜单
            hits = page.evaluate("""() => Array.from(document.querySelectorAll('a,li,span,div')).filter(e => /自动回复|关键词回复/.test(e.textContent||'') && e.children.length < 3).slice(0,10).map(e => e.tagName + '|' + (e.textContent||'').trim().slice(0,30) + '|' + (e.getAttribute('href')||''))""")
            print("==== MENU HITS ====")
            for h in hits: print("  ", h)
        finally:
            ctx.close()
            fh.close()


def get_token(page):
    page.goto(MP_HOME, wait_until="commit", timeout=60000)
    page.wait_for_timeout(6000)
    m = re.search(r"token=(\d+)", page.url)
    return m.group(1) if m else None


def dump(page, name):
    page.wait_for_timeout(5000)
    print("URL:", page.url)
    body = page.inner_text("body")
    print(f"==== BODY {name} (first 1200) ====")
    print(body[:1200])
    page.screenshot(path=str(OUT / f"{name}.png"))


def explore2():
    """打开自动回复页并 dump 结构"""
    with sync_playwright() as p:
        ctx, fh = launch(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            token = get_token(page)
            print("token:", token)
            page.goto(f"https://mp.weixin.qq.com/advanced/autoreply?t=ivr/reply&action=beadded&token={token}&lang=zh_CN",
                      wait_until="commit", timeout=60000)
            dump(page, "autoreply")
            for sel in ["text=关键词回复", "text=添加回复", "text=收到消息回复", "text=关注后回复"]:
                print(f"locator {sel}:", page.locator(sel).count())
        finally:
            ctx.close()
            fh.close()


def explore3():
    """点进「关键词回复」tab，dump 列表与「添加回复」入口"""
    with sync_playwright() as p:
        ctx, fh = launch(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            token = get_token(page)
            page.goto(f"https://mp.weixin.qq.com/advanced/autoreply?t=ivr/reply&action=beadded&token={token}&lang=zh_CN",
                      wait_until="commit", timeout=60000)
            page.wait_for_timeout(5000)
            page.locator("text=关键词回复").first.click()
            dump(page, "keyword-tab")
            for sel in ["text=添加回复", ".weui-desktop-btn:has-text('添加')", "a:has-text('添加回复')"]:
                print(f"locator {sel}:", page.locator(sel).count())
        finally:
            ctx.close()
            fh.close()


def explore4():
    """点「添加回复」，dump 表单结构"""
    with sync_playwright() as p:
        ctx, fh = launch(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            token = get_token(page)
            page.goto(f"https://mp.weixin.qq.com/advanced/autoreply?action=smartreply&t=ivr/keywords&token={token}&lang=zh_CN",
                      wait_until="commit", timeout=60000)
            page.wait_for_timeout(5000)
            page.locator("text=添加回复").first.click()
            dump(page, "add-form")
            # dump 输入框与可选消息类型
            inputs = page.evaluate("""() => Array.from(document.querySelectorAll('input,textarea')).filter(e=>e.offsetParent).map(e=>e.tagName+'|'+(e.placeholder||e.name||e.id)+'|'+e.type)""")
            print("==== VISIBLE INPUTS ===="); [print('  ', i) for i in inputs]
            radios = page.evaluate("""() => Array.from(document.querySelectorAll('.weui-desktop-form-radio, label')).filter(e=>e.offsetParent && /文字|图片|语音|视频/.test(e.textContent||'')).map(e=>(e.textContent||'').trim().slice(0,10))""")
            print("==== MSG TYPE OPTIONS ===="); [print('  ', r) for r in radios]
        finally:
            ctx.close()
            fh.close()


def explore5():
    """在添加表单里点「回复内容-添加」，dump 素材选择对话框"""
    with sync_playwright() as p:
        ctx, fh = launch(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            token = get_token(page)
            page.goto(f"https://mp.weixin.qq.com/advanced/autoreply?action=smartreply&t=ivr/keywords&token={token}&lang=zh_CN",
                      wait_until="commit", timeout=60000)
            page.wait_for_timeout(5000)
            page.locator("text=添加回复").first.click()
            page.wait_for_timeout(2000)
            # 「回复内容」区域的添加按钮（页面里第二个添加；第一个是关键词的添加）
            adds = page.locator("text=添加")
            print("添加 count:", adds.count())
            adds.nth(1).click()
            page.wait_for_timeout(2500)
            dump(page, "content-dialog")
            opts = page.evaluate("""() => Array.from(document.querySelectorAll('a,button,div,li')).filter(e=>e.offsetParent && /^(文字|图片|语音|视频|新建)/.test((e.textContent||'').trim()) && e.children.length<3).slice(0,15).map(e=>e.tagName+'|'+(e.textContent||'').trim().slice(0,12))""")
            print("==== DIALOG OPTIONS ===="); [print('  ', o) for o in opts]
            files = page.evaluate("""() => Array.from(document.querySelectorAll('input[type=file]')).map(e=>e.offsetParent!==null)""")
            print("file inputs visible:", files)
        finally:
            ctx.close()
            fh.close()


def explore6():
    """回复内容 → 选「图片」→ dump 素材库对话框"""
    with sync_playwright() as p:
        ctx, fh = launch(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            token = get_token(page)
            page.goto(f"https://mp.weixin.qq.com/advanced/autoreply?action=smartreply&t=ivr/keywords&token={token}&lang=zh_CN",
                      wait_until="commit", timeout=60000)
            page.wait_for_timeout(5000)
            page.locator("text=添加回复").first.click()
            page.wait_for_timeout(2000)
            # 回复内容区域的「添加」：找 class 含 appmsg 或在「回复内容」文本之后的添加按钮
            n = page.evaluate("""() => { const els = Array.from(document.querySelectorAll('a,button,span,div')); const idx = els.findIndex(e => (e.textContent||'').trim()==='回复内容'); const after = els.slice(idx).filter(e => (e.textContent||'').trim()==='添加' && e.offsetParent); return {idx, cnt: after.length}; }""")
            print("回复内容 ctx:", n)
            page.evaluate("""() => { const els = Array.from(document.querySelectorAll('a,button,span,div')); const idx = els.findIndex(e => (e.textContent||'').trim()==='回复内容'); const btn = els.slice(idx).find(e => (e.textContent||'').trim()==='添加' && e.offsetParent); btn && btn.click(); }""")
            page.wait_for_timeout(2000)
            page.locator("li:text-is('图片')").first.click()
            page.wait_for_timeout(3000)
            dump(page, "img-dialog")
            buttons = page.evaluate("""() => Array.from(document.querySelectorAll('a,button')).filter(e=>e.offsetParent && /上传|新建|确定|素材库/.test((e.textContent||'').trim())).slice(0,10).map(e=>e.tagName+'|'+(e.textContent||'').trim().slice(0,15))""")
            print("==== IMG DIALOG BUTTONS ===="); [print('  ', b) for b in buttons]
            files = page.evaluate("""() => Array.from(document.querySelectorAll('input[type=file]')).map(e=>e.offsetParent!==null)""")
            print("file inputs visible:", files)
        finally:
            ctx.close()
            fh.close()


def explore7():
    """点「添加内容」→ 选「图片」→ dump 上传区"""
    with sync_playwright() as p:
        ctx, fh = launch(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            token = get_token(page)
            page.goto(f"https://mp.weixin.qq.com/advanced/autoreply?action=smartreply&t=ivr/keywords&token={token}&lang=zh_CN",
                      wait_until="commit", timeout=60000)
            page.wait_for_timeout(5000)
            page.locator("text=添加回复").first.click()
            page.wait_for_timeout(2000)
            page.locator("text=添加内容").first.click()
            page.wait_for_timeout(1500)
            page.locator("li:text-is('图片')").first.click()
            page.wait_for_timeout(2500)
            dump(page, "img-upload")
            els = page.evaluate("""() => Array.from(document.querySelectorAll('a,button,span,div')).filter(e=>e.offsetParent && /素材库|上传|从素材|新建/.test((e.textContent||'').trim()) && e.children.length<3).slice(0,10).map(e=>e.tagName+'|'+(e.textContent||'').trim().slice(0,15))""")
            print("==== UPLOAD AREA ===="); [print('  ', e) for e in els]
            print("file inputs:", page.evaluate("""() => Array.from(document.querySelectorAll('input[type=file]')).map(e=>e.offsetParent!==null)"""))
        finally:
            ctx.close()
            fh.close()


def configure():
    """全自动：创建关键词规则「进群」→ 图片回复（上传群二维码）"""
    with sync_playwright() as p:
        ctx, fh = launch(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            token = get_token(page)
            page.goto(f"https://mp.weixin.qq.com/advanced/autoreply?action=smartreply&t=ivr/keywords&token={token}&lang=zh_CN",
                      wait_until="commit", timeout=60000)
            page.wait_for_timeout(5000)
            page.locator("text=添加回复").first.click()
            page.wait_for_timeout(1500)
            # 1. 规则名称
            page.fill("input[placeholder='输入规则名称']", "进群")
            # 2. 关键词 + 添加（关键词行内的 ⊕/添加）
            page.fill("input[placeholder='输入关键词']", "进群")
            page.evaluate("""() => { const inp = document.querySelector(\"input[placeholder='输入关键词']\"); let row = inp.closest('.weui-desktop-form__controls') || inp.parentElement; const btns = Array.from(document.querySelectorAll('a,button,span,i,div')).filter(e => e.offsetParent && (e.textContent||'').trim()==='添加' && row.contains(e)); (btns[btns.length-1]||btns[0]).click(); }""")
            page.wait_for_timeout(1000)
            # 3. 回复内容 → 添加内容 → 图片
            page.locator("text=添加内容").first.click()
            page.wait_for_timeout(1500)
            page.locator("li:text-is('图片')").first.click()
            page.wait_for_timeout(2500)
            # 4. 上传文件（filechooser 事件捕获）
            with page.expect_file_chooser(timeout=15000) as fc_info:
                page.locator("text=上传文件").first.click()
            fc_info.value.set_files(str(GROUP_QR))
            page.wait_for_timeout(8000)  # 等上传完成
            page.screenshot(path=str(OUT / "after-upload.png"))
            # 上传后的新图通常会自动选中；若未选中，点第一张
            selected = page.evaluate("""() => { const s = document.querySelectorAll('.weui-desktop-dialog__container .selected, .img-picker .selected, [class*=selected] img'); return s.length; }""")
            print("selected imgs:", selected)
            # 5. 确定
            page.locator("button:has-text('确定'), a:has-text('确定')").last.click()
            page.wait_for_timeout(2000)
            page.screenshot(path=str(OUT / "after-confirm.png"))
            # 6. 保存
            page.locator("button:has-text('保存'), a:has-text('保存')").last.click()
            page.wait_for_timeout(4000)
            body = page.inner_text("body")
            ok = "进群" in body and "添加回复" not in body.split("关键词回复")[1][:200]
            print("SAVE RESULT:", "rule visible" if ("进群" in body) else "NOT FOUND")
            page.screenshot(path=str(OUT / "after-save.png"))
        except Exception as e:
            page.screenshot(path=str(OUT / "error.png"))
            raise
        finally:
            ctx.close()
            fh.close()


def configure2():
    """改进版：上传后轮询定位新图，只点可见按钮"""
    with sync_playwright() as p:
        ctx, fh = launch(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            token = get_token(page)
            page.goto(f"https://mp.weixin.qq.com/advanced/autoreply?action=smartreply&t=ivr/keywords&token={token}&lang=zh_CN",
                      wait_until="commit", timeout=60000)
            page.wait_for_timeout(5000)
            page.locator("text=添加回复").first.click()
            page.wait_for_timeout(1500)
            page.fill("input[placeholder='输入规则名称']", "进群")
            page.fill("input[placeholder='输入关键词']", "进群")
            page.evaluate("""() => { const inp = document.querySelector(\"input[placeholder='输入关键词']\"); let row = inp.closest('.weui-desktop-form__controls') || inp.parentElement; const btns = Array.from(document.querySelectorAll('a,button,span,i,div')).filter(e => e.offsetParent && (e.textContent||'').trim()==='添加' && row.contains(e)); (btns[btns.length-1]||btns[0]).click(); }""")
            page.wait_for_timeout(1000)
            page.locator("text=添加内容").first.click()
            page.wait_for_timeout(1500)
            page.locator("li:text-is('图片')").first.click()
            page.wait_for_timeout(2500)
            # 找到可见上传按钮所在对话框内的 file input 索引
            fidx = page.evaluate("""() => { const btn = Array.from(document.querySelectorAll('span')).find(e => e.offsetParent && (e.textContent||'').trim()==='上传文件' && (e.parentElement&&e.parentElement.className||'').includes('single_upload_btn_')); const dlg = btn && btn.closest('.weui-desktop-dialog, .dialog_wrp') || document; const inputs = Array.from(document.querySelectorAll('input[type=file]')); return inputs.findIndex(inp => dlg.contains(inp)); }""")
            print("file input idx:", fidx)
            page.locator("input[type=file]").nth(fidx if fidx >= 0 else 0).set_input_files(str(GROUP_QR))
            # 轮询：页面出现新文件名
            found = False
            for i in range(30):
                page.wait_for_timeout(2000)
                body = page.inner_text("body")
                if "wechat-group-qrcode" in body or "group-qrcode" in body:
                    found = True
                    print(f"upload visible after {(i+1)*2}s")
                    break
            print("upload found:", found)
            page.screenshot(path=str(OUT / "c2-upload.png"))
            if not found:
                # 切到「我的图片」分组找
                page.locator("text=我的图片").first.click()
                page.wait_for_timeout(2000)
                print("in my-pics:", "wechat-group-qrcode" in page.inner_text("body"))
            # 点击新图（按 img title/alt 或相邻文件名定位）
            clicked = page.evaluate("""() => { const imgs = Array.from(document.querySelectorAll('.weui-desktop-dialog img, .img_picker img, .material img')); const hit = imgs.find(im => (im.title||im.alt||'').includes('group-qrcode') || (im.src||'').includes('group-qrcode')); if (hit) { hit.click(); return hit.title || hit.alt || hit.src.slice(-30); } return null; }""")
            print("clicked img:", clicked)
            if not clicked:
                # 兜底：点击文本含文件名的节点
                page.locator("text=wechat-group-qrcode").first.click()
            page.wait_for_timeout(1500)
            page.screenshot(path=str(OUT / "c2-selected.png"))
            # 只点对话框内可见的「确定」
            page.evaluate("""() => { const btns = Array.from(document.querySelectorAll('button,a')).filter(e => e.offsetParent && (e.textContent||'').trim()==='确定'); btns.sort((a,b)=>b.getBoundingClientRect().width-a.getBoundingClientRect().width); btns[0] && btns[0].click(); }""")
            page.wait_for_timeout(2500)
            page.screenshot(path=str(OUT / "c2-confirm.png"))
            # 保存（可见的保存按钮）
            page.evaluate("""() => { const btns = Array.from(document.querySelectorAll('button,a')).filter(e => e.offsetParent && (e.textContent||'').trim()==='保存'); btns[0] && btns[0].click(); }""")
            page.wait_for_timeout(5000)
            body = page.inner_text("body")
            print("rule on page:", "进群" in body)
            page.screenshot(path=str(OUT / "c2-save.png"))
        except Exception:
            page.screenshot(path=str(OUT / "error2.png"))
            raise
        finally:
            ctx.close()
            fh.close()


def configure3():
    """最终版：单次点击官方添加按钮，避免多空行"""
    with sync_playwright() as p:
        ctx, fh = launch(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            token = get_token(page)
            page.goto(f"https://mp.weixin.qq.com/advanced/autoreply?action=smartreply&t=ivr/keywords&token={token}&lang=zh_CN",
                      wait_until="commit", timeout=60000)
            page.wait_for_timeout(5000)
            page.locator("text=添加回复").first.click()
            page.wait_for_timeout(1500)
            page.fill("input[placeholder='输入规则名称']", "进群")
            page.fill("input[placeholder='输入关键词']", "进群")
            page.locator("button.weui-desktop-opr-btn_add").first.click()
            page.wait_for_timeout(1200)
            page.locator("text=添加内容").first.click()
            page.wait_for_timeout(1500)
            page.locator("li:text-is('图片')").first.click()
            page.wait_for_timeout(2500)
            fidx = page.evaluate("""() => { const btn = Array.from(document.querySelectorAll('span')).find(e => e.offsetParent && (e.textContent||'').trim()==='上传文件' && (e.parentElement&&e.parentElement.className||'').includes('single_upload_btn_')); const dlg = btn && btn.closest('.weui-desktop-dialog, .dialog_wrp') || document; const inputs = Array.from(document.querySelectorAll('input[type=file]')); return inputs.findIndex(inp => dlg.contains(inp)); }""")
            print("file input idx:", fidx)
            page.locator("input[type=file]").nth(fidx if fidx >= 0 else 0).set_input_files(str(GROUP_QR))
            found = False
            for i in range(30):
                page.wait_for_timeout(2000)
                if "wechat-group-qrcode" in page.inner_text("body"):
                    found = True
                    print(f"upload visible after {(i+1)*2}s")
                    break
            print("upload found:", found)
            # 上传后 mp 自动选中新图；直接点对话框内可见的「确定」
            page.evaluate("""() => { const btns = Array.from(document.querySelectorAll('button,a')).filter(e => e.offsetParent && (e.textContent||'').trim()==='确定'); btns.sort((a,b)=>b.getBoundingClientRect().width-a.getBoundingClientRect().width); btns[0] && btns[0].click(); }""")
            page.wait_for_timeout(2500)
            page.screenshot(path=str(OUT / "c3-confirm.png"))
            page.evaluate("""() => { const btns = Array.from(document.querySelectorAll('button,a')).filter(e => e.offsetParent && (e.textContent||'').trim()==='保存'); btns[0] && btns[0].click(); }""")
            page.wait_for_timeout(5000)
            body = page.inner_text("body")
            print("rule on page:", "进群" in body)
            page.screenshot(path=str(OUT / "c3-save.png"))
        except Exception:
            page.screenshot(path=str(OUT / "error3.png"))
            raise
        finally:
            ctx.close()
            fh.close()


def configure4():
    """修正版：上传后点文件名选图；删除空关键词行后再保存"""
    with sync_playwright() as p:
        ctx, fh = launch(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            token = get_token(page)
            page.goto(f"https://mp.weixin.qq.com/advanced/autoreply?action=smartreply&t=ivr/keywords&token={token}&lang=zh_CN",
                      wait_until="commit", timeout=60000)
            page.wait_for_timeout(5000)
            page.locator("text=添加回复").first.click()
            page.wait_for_timeout(1500)
            page.fill("input[placeholder='输入规则名称']", "进群")
            page.fill("input[placeholder='输入关键词']", "进群")
            page.locator("button.weui-desktop-opr-btn_add").first.click()
            page.wait_for_timeout(1200)
            # 删除多余空关键词行（值为空的输入行）
            del_empty = page.evaluate("""() => { const inputs = Array.from(document.querySelectorAll("input[placeholder='输入关键词']")).filter(e=>e.offsetParent); let removed = 0; for (const inp of inputs) { if (!inp.value.trim()) { let c = inp, btn = null; for (let i=0;i<5 && !btn;i++){ c = c.parentElement; btn = c.querySelector('.weui-desktop-opr-btn_remove'); } if (btn) { btn.click(); removed++; } } } return removed; }""")
            print("removed empty rows:", del_empty)
            page.wait_for_timeout(1000)
            # 确认仅剩一个关键词行且值为进群
            kws = page.evaluate("""() => Array.from(document.querySelectorAll(\"input[placeholder='输入关键词']\")).filter(e=>e.offsetParent).map(e=>e.value)""")
            print("keyword rows:", kws)
            page.locator("text=添加内容").first.click()
            page.wait_for_timeout(1500)
            page.locator("li:text-is('图片')").first.click()
            page.wait_for_timeout(2500)
            fidx = page.evaluate("""() => { const btn = Array.from(document.querySelectorAll('span')).find(e => e.offsetParent && (e.textContent||'').trim()==='上传文件' && (e.parentElement&&e.parentElement.className||'').includes('single_upload_btn_')); const dlg = btn && btn.closest('.weui-desktop-dialog, .dialog_wrp') || document; const inputs = Array.from(document.querySelectorAll('input[type=file]')); return inputs.findIndex(inp => dlg.contains(inp)); }""")
            page.locator("input[type=file]").nth(fidx if fidx >= 0 else 0).set_input_files(str(GROUP_QR))
            found = False
            for i in range(30):
                page.wait_for_timeout(2000)
                if "wechat-group-qrcode" in page.inner_text("body"):
                    found = True
                    print(f"upload visible after {(i+1)*2}s")
                    break
            print("upload found:", found)
            # 点文件名文本选中新图（实测有效）
            page.locator("text=wechat-group-qrcode").first.click()
            page.wait_for_timeout(1500)
            page.screenshot(path=str(OUT / "c4-selected.png"))
            page.evaluate("""() => { const btns = Array.from(document.querySelectorAll('button,a')).filter(e => e.offsetParent && (e.textContent||'').trim()==='确定'); btns.sort((a,b)=>b.getBoundingClientRect().width-a.getBoundingClientRect().width); btns[0] && btns[0].click(); }""")
            page.wait_for_timeout(2500)
            page.screenshot(path=str(OUT / "c4-confirm.png"))
            page.evaluate("""() => { const btns = Array.from(document.querySelectorAll('button,a')).filter(e => e.offsetParent && (e.textContent||'').trim()==='保存'); btns[0] && btns[0].click(); }""")
            page.wait_for_timeout(5000)
            body = page.inner_text("body")
            in_list = "进群" in body and "添加回复" not in body
            print("rule saved:", in_list)
            page.screenshot(path=str(OUT / "c4-save.png"))
        except Exception:
            page.screenshot(path=str(OUT / "error4.png"))
            raise
        finally:
            ctx.close()
            fh.close()


def explore_old():
    with sync_playwright() as p:
        ctx, fh = launch(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            page.goto(REPLY_URL, wait_until="commit", timeout=60000)
            page.wait_for_timeout(6000)
            print("URL:", page.url)
            body = page.inner_text("body")
            print("==== BODY (first 1500) ====")
            print(body[:1500])
            page.screenshot(path=str(OUT / "explore.png"), full_page=False)
            # 找按钮
            for sel in ["text=添加回复", "text=关键词回复", "text=自动回复"]:
                n = page.locator(sel).count()
                print(f"locator {sel}: {n}")
        finally:
            ctx.close()
            fh.close()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "explore"
    {"explore": explore, "explore2": explore2, "explore3": explore3, "explore4": explore4, "explore5": explore5, "explore6": explore6, "explore7": explore7, "configure": configure, "configure2": configure2, "configure3": configure3, "configure4": configure4}.get(cmd, explore)()
