# 封面生成器：金白立体大字 + 主题背景 + 抠好的人像。示例内容：泡咖啡。
# 用法：把本文件和 hyperframes.json 复制进封面工程文件夹，assets/ 里放好素材，改 EP，运行 python3 cover.py，
#      会生成 cover_h（横 16:9）、cover_v（竖 9:16）、cover_43（横 4:3）、cover_34（竖 3:4）四个文件夹，
#      再对每个文件夹截一帧出图（见 SKILL.md 第七步）。
#
# assets/ 里需要：
#   fonts/zh.ttf   中文字体
#   person.png     透明底人像（用用户本人的原始照片或视频截帧抠出来，衣服和正片一致）
#   bg_h.png       横版主题背景（无人无字），bg_v.png 竖版主题背景（可以和横版是同一张）
#   prop.png       透明底道具（可选，一眼能看懂的东西）
import os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))

EP = dict(
    en="BETTER COFFEE",            # 顶部一行小英文（可留空 ""）
    h_left="水温", h_right="90度",  # 横版：人物左右两侧的大字，各 2 到 3 个字
    v_line1="泡咖啡", v_line2="别用开水",  # 竖版：上面两行大字（第二行变黄）。第一行最多 4 个字，多了右边会被裁
    tag="一分钟学会",               # 红色小标签
    person="person.png",
    prop="",                        # 有透明底道具就写文件名，如 "prop.png"
    bg_h="bg_h.png", bg_v="bg_v.png",
)

CSS = '''
@font-face { font-family:"ZH"; src:url("assets/fonts/zh.ttf"); }
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:%(W)dpx; height:%(H)dpx; overflow:hidden; background:#111; }
#root { position:relative; width:100%%; height:100%%; overflow:hidden; font-family:"ZH", sans-serif; }
#bg { position:absolute; inset:-20px; background:url("assets/%(bg)s") center/cover; filter:blur(4px) saturate(1.1); }
#shade { position:absolute; inset:0; background:%(shade)s; }
.word { position:absolute; white-space:nowrap; line-height:1; transform:skewX(-6deg); }
.word .b, .word .f { position:absolute; left:0; top:0; }
.word .b { color:#1b1308; -webkit-text-stroke:%(stroke)dpx #1b1308; text-shadow:0 %(depth)dpx 0 #000, 0 %(depth2)dpx 30px rgba(0,0,0,0.55); }
.word .f { background:linear-gradient(180deg,#fffef6 0%%,#fff3cc 48%%,#e6c25e 100%%); -webkit-background-clip:text; background-clip:text; color:transparent; }
.word.y .f { background:linear-gradient(180deg,#fff7b0 0%%,#ffd83a 55%%,#f0a91a 100%%); -webkit-background-clip:text; background-clip:text; }
.word .ghost { visibility:hidden; }
#en { position:absolute; color:#fff; font-family:"Inter",sans-serif; font-weight:800; letter-spacing:0.28em; text-shadow:0 2px 10px rgba(0,0,0,0.6); }
#tag { position:absolute; background:#d8402f; color:#fff; padding:10px 26px; border-radius:8px; box-shadow:0 8px 20px rgba(0,0,0,0.35); white-space:nowrap; }
.pose, .prop { position:absolute; filter:drop-shadow(0 20px 40px rgba(0,0,0,0.45)); }
'''

def word(id_, text, x, y, size, cls=""):
    return (f'<div class="word {cls}" id="{id_}" style="left:{x}px; top:{y}px; font-size:{size}px;">'
            f'<span class="ghost">{text}</span><span class="b">{text}</span><span class="f">{text}</span></div>')

def page(W, H, body, css_vars):
    css = CSS % css_vars
    return f'''<!doctype html>
<html lang="zh"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{css}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="1" data-width="{W}" data-height="{H}">
{body}
</div>
<script>const tl = gsap.timeline({{ paused: true }}); tl.to("#root", {{ opacity: 1, duration: 1 }}, 0); window.__timelines["main"] = tl; tl.seek(0);</script>
</body></html>'''

def build(folder, html):
    d = os.path.join(HERE, folder); os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, "assets")
    if os.path.isdir(dst): shutil.rmtree(dst)          # 每次重建，复制一份素材（跨平台，不用软链接）
    shutil.copytree(os.path.join(HERE, "assets"), dst)
    if os.path.exists(os.path.join(HERE, "hyperframes.json")): shutil.copy(os.path.join(HERE, "hyperframes.json"), d)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html)

e = EP
en = lambda W, top, size: f'<div id="en" style="left:0; width:{W}px; text-align:center; top:{top}px; font-size:{size}px;">{e["en"]}</div>' if e["en"] else ""
prop = lambda style: f'<img class="prop" src="assets/{e["prop"]}" style="{style}" />' if e["prop"] else ""
SH_H = "linear-gradient(90deg, rgba(0,0,0,0.45), rgba(0,0,0,0.15) 50%, rgba(0,0,0,0.45))"
SH_V = "linear-gradient(180deg, rgba(0,0,0,0.55), rgba(0,0,0,0.15) 45%, rgba(0,0,0,0.35))"

# 横 16:9：人居中，两个大字分在左右，道具左下
build("cover_h", page(1920, 1080, f'''<div id="bg"></div><div id="shade"></div>{en(1920, 46, 30)}
{word("hl", e["h_left"], 70, 330, 300)}
{word("hr", e["h_right"], 1250, 330, 300)}
{prop("left:90px; top:700px; height:330px;")}
<img class="pose" src="assets/{e["person"]}" style="left:50%; bottom:0; height:1000px; transform:translateX(-50%);" />
<div id="tag" style="left:1280px; top:700px; font-size:44px;">{e["tag"]}</div>''',
    dict(W=1920, H=1080, bg=e["bg_h"], stroke=22, depth=12, depth2=18, shade=SH_H)))

# 竖 9:16：上面两行大字，人在下半
build("cover_v", page(1080, 1920, f'''<div id="bg"></div><div id="shade"></div>{en(1080, 120, 30)}
{word("v1", e["v_line1"], 90, 170, 220)}
{word("v2", e["v_line2"], 120, 410, 220, "y")}
<div id="tag" style="left:50%; top:665px; transform:translateX(-50%); font-size:44px;">{e["tag"]}</div>
<img class="pose" src="assets/{e["person"]}" style="left:50%; bottom:0; height:1180px; transform:translateX(-50%);" />
{prop("left:70px; top:1215px; height:300px; transform:rotate(-4deg);")}''',
    dict(W=1080, H=1920, bg=e["bg_v"], stroke=20, depth=11, depth2=16, shade=SH_V)))

# 横 4:3（1440x1080）
build("cover_43", page(1440, 1080, f'''<div id="bg"></div><div id="shade"></div>{en(1440, 40, 26)}
{word("hl", e["h_left"], 30, 330, 235)}
{word("hr", e["h_right"], 955, 330, 235)}
{prop("left:30px; top:770px; height:280px;")}
<img class="pose" src="assets/{e["person"]}" style="left:50%; bottom:0; height:980px; transform:translateX(-50%);" />
<div id="tag" style="left:975px; top:660px; font-size:40px;">{e["tag"]}</div>''',
    dict(W=1440, H=1080, bg=e["bg_h"], stroke=20, depth=11, depth2=16, shade=SH_H)))

# 竖 3:4（1080x1440）
build("cover_34", page(1080, 1440, f'''<div id="bg"></div><div id="shade"></div>{en(1080, 52, 26)}
{word("v1", e["v_line1"], 160, 100, 190)}
{word("v2", e["v_line2"], 160, 310, 190, "y")}
<div id="tag" style="left:50%; top:520px; transform:translateX(-50%); font-size:38px;">{e["tag"]}</div>
<img class="pose" src="assets/{e["person"]}" style="left:50%; bottom:0; height:800px; transform:translateX(-50%);" />
{prop("left:185px; top:945px; height:210px; transform:rotate(-4deg);")}''',
    dict(W=1080, H=1440, bg=e["bg_v"], stroke=18, depth=10, depth2=14, shade=SH_V)))
print("ok：cover_h cover_v cover_43 cover_34")
