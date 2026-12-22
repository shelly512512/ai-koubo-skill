# 横版全屏口播模板（1920x1080）。示例内容：怎么泡一杯好喝的咖啡。
# 用法：把本文件和 hyperframes.json 复制进工程文件夹，assets/ 里放好素材，
#      改下面“要改的部分”，运行 python3 gen.py，生成 index.html。
#
# assets/ 里需要的文件（缺哪个，对应元素就不出现，不会报错）：
#   host.png        数字人的静态画面（用户的照片，或数字人视频的第一帧）
#   host.mp4        数字人视频（对口型的那条）
#   host_last.png   数字人视频最后一帧（视频比配音短时垫底用，可选）
#   vo.wav          定稿配音
#   fonts/zh.ttf    中文字体文件（如开源的思源黑体 Noto Sans SC，文件名改成 zh.ttf；.otf 也行，改 FONT_FILE）
#   props/*.png     透明底道具图
#   inserts/*.jpg   全屏写实插图
#   sfx/*.mp3       音效（可从 HyperFrames 的 media-use 技能自带音效库复制）
#   music/bed.mp3   配乐（可选）
import os, json, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
def has(p): return os.path.exists(os.path.join(HERE, p))
def probe(p):
    """用 ffprobe 读时长，读不到返回 None。"""
    if not has(p) or not shutil.which("ffprobe"): return None
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", os.path.join(HERE, p)],
                             capture_output=True, text=True, check=True).stdout
        return float(json.loads(out)["format"]["duration"])
    except Exception:
        return None

# ======================== 要改的部分 ========================
W, H = 1920, 1080
FONT_FILE = "assets/fonts/zh.ttf"
KICKER = "泡咖啡，水温最要紧"                 # 顶部一行小栏目名，和标题、封面用同一个钩子

# 每句：(开始秒, 结束秒, 字幕)。时间来自 tools/align_lines.py 的输出。字幕句末不加标点；<b>关键词</b> 变黄
LINES = [
    (0.0, 3.6, "泡咖啡最常见的错，是水<b>太烫</b>"),
    (3.6, 7.4, "刚烧开的水直接冲，咖啡会又苦又涩"),
    (7.4, 11.2, "其实九十度左右<b>刚刚好</b>"),
    (11.2, 16.0, "烧开以后，开着盖子等一分钟就差不多"),
    (16.0, 20.4, "粉和水大约<b>一比十五</b>，用秤称一下最准"),
    (20.4, 24.6, "下次泡之前，先<b>等一分钟</b>，你会喝出不一样的味道"),
]

# 人物位置：数字人画面里人偏右、左边留白时设 0。人在正中间时设 300 左右，人整体右移、左缘渐隐，给左侧道具让位
HOST_SHIFT = 0
# 镜头放大时对准的位置（脸大概在画面的哪里，横向%、纵向%）
FACE_ORIGIN = "72% 36%"

# 换句切景别：(时刻, 放大倍数)，硬切。1.0 是中景，1.35 左右是近景，不要超过 1.6（会糊）
CUTS = [(3.6, 1.35), (7.4, 1.0), (16.0, 1.35), (20.4, 1.0)]
# 重音推镜：(时刻, 从, 到)，整条只放 1 到 2 处，放在最关键的词上
PUSHES = [(9.0, 1.0, 1.12)]

# 全屏写实插图：(开始, 结束, 图片)。期间人物缩到右侧小窗。数字人连续露脸别超过五六秒，靠它切走
INSERTS = [(11.2, 16.0, "assets/inserts/insert1.jpg")]

# 音效：(文件名不带 .mp3, 第几句（从 0 数）, 该句开始后几秒, 音量)
SFX = [("whoosh-short", 0, 0.05, 0.35), ("pop", 0, 1.6, 0.40),
       ("whoosh", 1, 0.0, 0.30), ("impact-bass-1", 2, 1.9, 0.45),
       ("whoosh-cinematic", 3, -0.15, 0.18), ("click", 4, 1.2, 0.30),
       ("whoosh-short", 5, 0.05, 0.30), ("chime", 5, 2.6, 0.35)]
MUSIC_VOLUME = 0.10
# ======================== 要改的部分结束 ========================

VO = probe("assets/vo.wav") or LINES[-1][1]
DUR = round(max(LINES[-1][1], VO) + 0.6, 2)
HOST_DUR = probe("assets/host.mp4") or VO
S = [l[0] for l in LINES]
def sd(i):  # 第 i 句画面的显示时长（多留 0.1 秒交叉）
    end = LINES[i + 1][0] if i + 1 < len(LINES) else DUR
    return round(min(end + 0.1, DUR) - S[i], 2)
def img(id_, src, cls, extra=""):
    return f'<img id="{id_}" class="{cls}" src="{src}" {extra}/>' if has(src) else ""

caps = "\n".join(
    f'      <div class="cap clip" id="c{i}" data-start="{s:.2f}" data-duration="{e - s:.2f}" data-track-index="{30 + i}">{t}</div>'
    for i, (s, e, t) in enumerate(LINES))
cap_tl = "\n".join(
    f'      tl.fromTo("#c{i}", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.22, ease: "power2.out" }}, {s:.2f});'
    for i, (s, e, t) in enumerate(LINES))

host_bg = "assets/host_last.png" if has("assets/host.mp4") and has("assets/host_last.png") else "assets/host.png"
host_img = img("hostbg", host_bg, "hostlayer")
host_vid = (f'<video id="hostv" class="clip hostlayer" src="assets/host.mp4" data-start="0" data-duration="{HOST_DUR:.2f}" '
            f'data-track-index="2" muted playsinline></video>') if has("assets/host.mp4") else ""
vo = (f'<audio id="vo" src="assets/vo.wav" data-start="0" data-duration="{VO:.2f}" data-track-index="40" data-volume="1"></audio>'
      if has("assets/vo.wav") else "")
music = (f'<audio id="bed" src="assets/music/bed.mp3" data-start="0" data-duration="{DUR:.2f}" data-track-index="45" '
         f'data-volume="{MUSIC_VOLUME}"></audio>') if has("assets/music/bed.mp3") else ""
# 每个 audio 都必须有 id，不然渲染时会被静音
sfx = "\n".join(
    f'      <audio id="sfx{i}" src="assets/sfx/{f}.mp3" data-start="{max(0, S[k] + d):.2f}" data-track-index="{50 + i}" data-volume="{v}"></audio>'
    for i, (f, k, d, v) in enumerate(SFX) if has(f"assets/sfx/{f}.mp3"))
inserts = "\n".join(
    f'      <div id="ins{i}" class="insert clip" data-start="{a:.2f}" data-duration="{b - a:.2f}" data-track-index="{20 + i}">'
    f'<img src="{src}" /><div class="note">画面为示意</div></div>'
    for i, (a, b, src) in enumerate(INSERTS) if has(src))
ins_tl = "\n".join(
    f'''      tl.set("#pip", {{ zIndex: 6 }}, {a:.2f});
      tl.to("#pip", {{ scale: 0.24, borderRadius: 70, boxShadow: "0 0 0 16px #ffffff, 0 30px 60px rgba(0,0,0,0.35)", duration: 0.35, ease: "power2.inOut" }}, {a:.2f});
      tl.fromTo("#ins{i} img", {{ scale: 1.0 }}, {{ scale: 1.08, duration: {b - a:.2f}, ease: "none" }}, {a:.2f});
      tl.to("#pip", {{ scale: 1, borderRadius: 0, boxShadow: "0 0 0 0px #ffffff, 0 0 0 rgba(0,0,0,0)", duration: 0.35, ease: "power2.inOut" }}, {b - 0.35:.2f});
      tl.set("#pip", {{ zIndex: 1 }}, {b:.2f});'''
    for i, (a, b, src) in enumerate(INSERTS) if has(src))
cuts_tl = "\n".join(f'      tl.set("#cam", {{ scale: {z} }}, {t:.2f});' for t, z in CUTS)
push_tl = "\n".join(f'      tl.fromTo("#cam", {{ scale: {a} }}, {{ scale: {b}, duration: 0.35, ease: "power2.out" }}, {t:.2f});' for t, a, b in PUSHES)
shift_css = (f"left:{HOST_SHIFT}px; -webkit-mask-image:linear-gradient(90deg, transparent 0, #000 260px); mask-image:linear-gradient(90deg, transparent 0, #000 260px);"
             if HOST_SHIFT else "left:0;")

html = f'''<!doctype html>
<html lang="zh" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "ZH"; src: url("{FONT_FILE}"); }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:#eceae6; }}
      #root {{ position:relative; width:100%; height:100%; overflow:hidden; font-family:"ZH", sans-serif; color:#13233f; }}
      #pip {{ position:absolute; inset:0; overflow:hidden; z-index:1; transform-origin:96% 70%; background:#eceae6; }}
      #cam {{ position:absolute; inset:0; transform-origin:{FACE_ORIGIN}; }}
      #hostwrap {{ position:absolute; top:0; width:{W}px; height:{H}px; {shift_css} }}
      .hostlayer {{ position:absolute; left:0; top:0; width:{W}px; height:{H}px; object-fit:cover; }}
      #kicker {{ position:absolute; left:80px; top:64px; z-index:3; display:flex; align-items:center; gap:16px; font-size:30px; color:#2a3550; letter-spacing:0.08em; background:rgba(255,255,255,0.88); padding:10px 22px; border-radius:10px; }}
      #kicker i {{ display:block; width:46px; height:6px; background:#d8402f; border-radius:3px; }}
      #stage {{ position:absolute; left:70px; top:120px; width:1000px; height:620px; z-index:2; }}
      .scene {{ position:absolute; left:0; top:0; width:1000px; height:620px; }}
      .prop {{ position:absolute; filter: drop-shadow(0 26px 30px rgba(20,30,50,0.22)); }}
      .big {{ position:absolute; font-size:150px; line-height:1; color:#13233f; white-space:nowrap; }}
      .mid {{ position:absolute; font-size:64px; line-height:1.2; color:#13233f; white-space:nowrap; }}
      .small {{ position:absolute; font-size:34px; color:#5b6576; white-space:nowrap; }}
      .red {{ color:#d8402f; }}
      .seal {{ position:absolute; border:12px solid #d8402f; border-radius:22px; color:#d8402f; white-space:nowrap; text-align:center; letter-spacing:0.04em; filter:url(#grunge); }}
      .insert {{ position:absolute; inset:0; z-index:5; overflow:hidden; background:#000; }}
      .insert img {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }}
      .insert .note {{ position:absolute; right:36px; top:30px; font-size:28px; color:rgba(255,255,255,0.85); text-shadow:0 2px 6px rgba(0,0,0,0.6); }}
      /* 第 1 句 */
      #kettle {{ left:20px; top:80px; height:480px; }}
      #s1big {{ left:520px; top:150px; }}
      #s1sub {{ left:528px; top:330px; }}
      /* 第 2 句 */
      #cup {{ left:0px; top:150px; height:420px; }}
      #s2a {{ left:500px; top:130px; }}
      #s2b {{ left:500px; top:250px; font-size:110px; }}
      /* 第 3 句 */
      #s3pre {{ left:20px; top:40px; }}
      #s3num {{ left:20px; top:170px; font-size:220px; }}
      #s3seal {{ left:470px; top:330px; width:420px; height:170px; font-size:96px; line-height:146px; transform:rotate(-8deg); }}
      /* 第 5 句 */
      #card {{ position:absolute; left:20px; top:60px; width:900px; padding:44px 52px 50px; background:#ffffff; border-radius:18px; box-shadow:0 30px 70px rgba(20,30,50,0.16); }}
      #card .h {{ font-size:40px; color:#13233f; display:flex; align-items:center; gap:18px; }}
      #card .h span {{ font-size:28px; color:#fff; background:#13233f; padding:6px 14px; border-radius:6px; letter-spacing:0.1em; }}
      #card .b {{ margin-top:30px; font-size:44px; line-height:1.75; color:#2a3550; }}
      #card .ratio {{ font-size:120px; color:#d8402f; margin-top:10px; }}
      .mk {{ position:relative; white-space:nowrap; font-style:normal; z-index:0; isolation:isolate; }}
      .mk::before {{ content:""; position:absolute; left:-4px; right:-4px; bottom:6px; height:22px; background:rgba(255,200,60,0.6); z-index:-1; transform:scaleX(var(--s,0)); transform-origin:left; }}
      /* 第 6 句 */
      #timer {{ left:40px; top:60px; height:500px; }}
      #s6a {{ left:440px; top:110px; }}
      #s6b {{ left:440px; top:200px; font-size:130px; }}
      #s6c {{ left:444px; top:380px; font-size:52px; }}
      /* 字幕：白字、黑描边、居中、关键词黄色 */
      #caps {{ position:absolute; left:110px; top:968px; width:1700px; height:110px; z-index:10; }}
      .cap {{ position:absolute; left:0; top:0; width:100%; text-align:center; font-size:46px; line-height:1.3; color:#ffffff; letter-spacing:0.02em;
        -webkit-text-stroke:7px #111; paint-order:stroke fill; text-shadow:0 3px 10px rgba(0,0,0,0.35); }}
      .cap b {{ color:#ffd23f; font-weight:inherit; }}
    </style>
  </head>
  <body>
    <svg width="0" height="0" style="position:absolute"><filter id="grunge"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.2 1.6"/><feComposite in="SourceGraphic" operator="in"/></filter></svg>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-width="{W}" data-height="{H}">
      <div id="pip"><div id="cam"><div id="hostwrap">
        {host_img}
        {host_vid}
      </div></div></div>
      <div id="kicker" class="clip" data-start="0" data-duration="{DUR:.2f}" data-track-index="3"><i></i>{KICKER}</div>
      <div id="stage">
        <div id="sc1" class="scene clip" data-start="{S[0]:.2f}" data-duration="{sd(0):.2f}" data-track-index="4">
          {img("kettle", "assets/props/kettle_cut.png", "prop")}
          <div id="s1big" class="big red">太烫了</div>
          <div id="s1sub" class="small">最常见的那个错</div>
        </div>
        <div id="sc2" class="scene clip" data-start="{S[1]:.2f}" data-duration="{sd(1):.2f}" data-track-index="5">
          {img("cup", "assets/props/cup_cut.png", "prop")}
          <div id="s2a" class="mid">刚烧开直接冲</div>
          <div id="s2b" class="big">又苦又涩</div>
        </div>
        <div id="sc3" class="scene clip" data-start="{S[2]:.2f}" data-duration="{sd(2):.2f}" data-track-index="6">
          <div id="s3pre" class="mid">其实只要</div>
          <div id="s3num" class="big">90°C</div>
          <div id="s3seal" class="seal">刚刚好</div>
        </div>
        <div id="sc5" class="scene clip" data-start="{S[4]:.2f}" data-duration="{sd(4):.2f}" data-track-index="8">
          <div id="card">
            <div class="h"><span>小贴士</span>粉水比例</div>
            <div class="ratio">1 : 15</div>
            <div class="b">15 克咖啡粉，配 <em class="mk" id="mk1">225 克水</em>，<em class="mk" id="mk2">用秤称最准</em></div>
          </div>
        </div>
        <div id="sc6" class="scene clip" data-start="{S[5]:.2f}" data-duration="{sd(5):.2f}" data-track-index="9">
          {img("timer", "assets/props/timer_cut.png", "prop")}
          <div id="s6a" class="small">下次泡之前</div>
          <div id="s6b" class="big">等一分钟</div>
          <div id="s6c" class="mid">味道会不一样</div>
        </div>
      </div>
{inserts}
      <div id="caps">
{caps}
      </div>
      {vo}
      {music}
{sfx}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      const S = {S};
      // 每一幕的主道具在该幕开始 0.1 秒内出场，左边不留空
      tl.fromTo("#kicker", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "power2.out" }}, 0.1);
      // 第 1 句
      tl.fromTo("#kettle", {{ y: -700, rotation: -8 }}, {{ y: 0, rotation: 0, duration: 0.55, ease: "bounce.out" }}, S[0] + 0.05);
      tl.fromTo("#s1big", {{ scale: 2.4, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.3, ease: "back.out(2.2)" }}, S[0] + 1.6);
      tl.fromTo("#s1sub", {{ opacity: 0, x: -20 }}, {{ opacity: 1, x: 0, duration: 0.3 }}, S[0] + 1.9);
      // 第 2 句
      tl.fromTo("#cup", {{ x: -500, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.35, ease: "power3.out" }}, S[1] + 0.05);
      tl.fromTo("#s2a", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, S[1] + 0.3);
      tl.fromTo("#s2b", {{ scale: 2.6, opacity: 0, rotation: -6 }}, {{ scale: 1, opacity: 1, rotation: -3, duration: 0.22, ease: "power4.in" }}, S[1] + 2.0);
      // 第 3 句：印章砸下的时刻对准说出关键词的那一刻
      tl.fromTo("#s3pre", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.3 }}, S[2] + 0.05);
      tl.fromTo("#s3num", {{ opacity: 0, scale: 0.8 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(1.6)" }}, S[2] + 0.6);
      tl.fromTo("#s3seal", {{ scale: 3.2, opacity: 0, rotation: -24 }}, {{ scale: 1, opacity: 1, rotation: -8, duration: 0.2, ease: "power4.in" }}, S[2] + 1.9);
      tl.fromTo("#stage", {{ x: 0 }}, {{ keyframes: [{{ x: -14 }}, {{ x: 11 }}, {{ x: -7 }}, {{ x: 4 }}, {{ x: 0 }}], duration: 0.3 }}, S[2] + 2.1);
      // 第 5 句：卡片 + 荧光笔
      tl.fromTo("#card", {{ y: 60, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.45, ease: "power3.out" }}, S[4] + 0.05);
      tl.fromTo("#mk1", {{ "--s": 0 }}, {{ "--s": 1, duration: 0.5, ease: "power2.out" }}, S[4] + 1.4);
      tl.fromTo("#mk2", {{ "--s": 0 }}, {{ "--s": 1, duration: 0.5, ease: "power2.out" }}, S[4] + 2.8);
      // 第 6 句
      tl.fromTo("#timer", {{ y: 600, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.45, ease: "back.out(1.3)" }}, S[5] + 0.05);
      tl.fromTo("#s6a", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, S[5] + 0.3);
      tl.fromTo("#s6b", {{ scale: 2, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.25, ease: "back.out(2)" }}, S[5] + 1.0);
      tl.fromTo("#s6c", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.3 }}, S[5] + 2.4);
      // 镜头：换句切景别 + 重音推镜
{cuts_tl}
{push_tl}
      // 插图：人物缩到右侧小窗，插图缓慢推近，结束时放大回满屏
{ins_tl}
      // 字幕
{cap_tl}
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(html)
print("ok 时长", DUR, "秒；配音", round(VO, 2), "秒")
