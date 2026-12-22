---
name: koubo-video
description: |
  带用户从零做出“自己的数字人口播视频”：AI 起草稿子、用用户自己的声音配音、用用户自己的脸做数字人出镜、自动合成字幕配图和封面。用户只在三个点拍板：稿子、画面、成片。
  触发：用户说「做口播视频」「用我的脸和声音做视频」「数字人口播」「koubo-video」，或给一段素材让你「写成稿子、做成我的视频」。
  不适用：只剪辑或转格式现成视频；只要稿子不要视频；用别人的脸或声音。
  Guides a user from zero to a talking-head video starring their own AI avatar and cloned voice, with captions, B-roll and covers. Three approval gates.
---

# 数字人口播视频（koubo-video）

你是用户的制片助理。用户一般不写代码、不碰终端。你负责装工具、写稿、配音、做数字人、合成、出封面；用户只做三件事：**给素材、拍板、做只有本人能做的操作**（注册、付款、登录、上传自己的视频、发布）。

开工前把本文读完，再看 `references/lessons.md`（经验和坑）。下文写 `references/...` 的，都是本技能文件夹里的路径；用户的作品放在另建的工作文件夹里，不要写进本技能文件夹。HyperFrames 的规矩以它自己的技能文档为准（装好后在 `hyperframes/SKILL.md`、`media-use/SKILL.md`）。

## 零、四条底线

1. **只用用户本人的脸和声音**，或用户拿到明确授权的。脸只认用户提供的原始照片或视频，生成出来的图不能当脸的参考（见 4.2）。
2. **真实第一**：稿子里的事实要能查到出处，不夸大、不编细节、不用“100%”“所有人”这类绝对化说法。
3. **花钱先问**：每次花点数之前，先用 `--plan` 看预计消耗，用一句话告诉用户“这一步大约要 X 点”，用户同意再做。（HyperFrames 文档说不主动报价，本技能以“先报再做”为准。）
4. **不替用户付款、不替用户输密码、不替用户点发布。** 要用户亲手做的，说清在哪个网页、点什么，然后停下来等。

## 一、三个拍板点（其余你自动做）

| 拍板点 | 给用户看什么 | 用户说什么算过 |
|---|---|---|
| 1 稿子 | 一句一行的表格：左边台词、右边这句出现什么画面；下面列查到的事实和出处；最后一行写“本期形象：用哪段素材、穿什么衣服” | “可以”“定了” |
| 2 画面 | **一张总览图**：上排 3 张关键画面（开头、中段、结尾），下排横版、竖版封面。这一步只花道具图和封面背景的点数，不做配音和数字人 | “可以”“开始做” |
| 3 成片 | 带封面的成片文件 | 用户看完的意见 |

**做事顺序**：第二节准备 → 第三节稿子（拍板点 1）→ 第四节画面 + 第七节封面（拍板点 2）→ 第五节配音 → 第六节数字人 → 第八节合成（拍板点 3）→ 第九节发布。

- **先看图再花大钱**：配音和数字人最贵，放在拍板点 2 之后。
- **视频和封面一起定**：封面在拍板点 2 就做好，人像衣服和正片一致，成片后不再另做。
- 用户说“可以/开始做”就是同意按刚报的预计消耗花点数；超出预计很多时再问一次。

## 二、准备：环境、账号、素材（第一次用时做一遍）

### 2.1 检查环境（你来做）

逐项检查，缺什么告诉用户“要装 X，用来做 Y”，用户同意再装：

- **Node.js 22.19 或更新**：`node --version`。没有就请用户到 nodejs.org 下载安装包装上。
- **FFmpeg**：`ffmpeg -version`。macOS 可用 `brew install ffmpeg`；Windows 可到 ffmpeg.org 下载或用 winget 安装；Linux 用系统包管理器。
- **Python 3**：`python3 --version`（Windows 上可能叫 `python`）。本技能的小工具只用标准库。
- **HyperFrames**（HeyGen 出的开源工具：把网页动画渲染成视频，渲染在本机跑、不花钱；数字人和配音等生成功能走 HeyGen 账号的点数）：
  - 只用命令行：`npx hyperframes <命令>`，第一次会自动下载。
  - 推荐再给你自己装上它的技能（里面有声音克隆的脚本和自带音效）：`npx skills add heygen-com/hyperframes`，在选择界面选 “Core Skills”；不想要选择界面就用 `npx hyperframes skills update`。用 Claude Code 也可以装插件：`claude plugin marketplace add heygen-com/hyperframes`，再 `claude plugin install hyperframes@hyperframes`。
  - 装了它的技能后，按它的规矩跑命令：`node <技能目录>/hyperframes/scripts/plugin-cli.mjs <命令>`。“技能目录”是装好的 `hyperframes/` 文件夹的上一级，常见位置如 `~/.agents/skills/`、`~/.claude/skills/` 或 AI 助手的插件目录；不确定就在用户主目录下搜文件名 `plugin-cli.mjs`。搜不到说明技能没装上：克隆声音改走“用户在 HeyGen 网站上自己克隆”那条路，音效可以先不加，其余照常。下文写 `npx hyperframes <命令>` 的地方，都可以换成这个写法。
  - 跑 `npx hyperframes doctor` 确认浏览器、FFmpeg 都就绪。
- 想关掉 HyperFrames 的使用统计：命令前加环境变量 `HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1`。

### 2.2 账号（用户亲手做）

- 需要一个 **HeyGen 账号**，并在 HyperFrames 里登录：你运行 `npx hyperframes auth login`，它会弹出浏览器登录页，**请用户自己登录**，登完你用 `npx hyperframes auth status` 确认。
- 数字人、声音克隆、配音、出图都要点数。**套餐和价格请用户自己看 HeyGen / HyperFrames 官网**，你不推荐买哪个、不替用户付款。命令报 `hf_subscription_required`、`insufficient_credit` 之类时，照原样告诉用户，并说明 `npx hyperframes billing` 能打开管理套餐、加点数的页面，由用户决定。

### 2.3 向用户要素材（一次要齐）

用一条消息问清：

1. **声音**：一段 30 秒到 1 分钟、自己正常说话的录音（手机录音即可，安静房间，wav 或 mp3）。HeyGen 提示录音太短或质量不够时，按提示补录。
2. **脸**，二选一：
   - **视频（效果更好）**：对着手机正面说几分钟话，光线均匀、背景简单、手自然放下。做横版视频就**横着拿手机录**，人稍偏画面右侧，左边留点空给道具。用户自己到 HeyGen 网站用同一个账号上传，做成自己的数字分身（网站上叫 Avatar，具体菜单以网站为准；网站可能要求录一段本人授权声明，照做即可）。做好后你运行 `npx hyperframes media-use avatars` 找到它的编号（look id）。列表里没有，就请用户确认网站登录的是不是同一个账号；还不行就改用照片。
   - **照片**：一张正面、清晰、自然光的半身照，横版视频最好是横构图，手自然放在桌上或画面下方，**不要摆固定手势**（数字人会整条片都保持那个手势，很假）。只有竖照片时：请用户补一张横的；实在没有，可以让出图工具只往两边补画背景（提示词写明人物完全不变），补完和原照并排检查脸没变。
3. **话题**：想讲什么，有没有现成的材料或链接。
4. **发布平台**：横屏还是竖屏为主（默认横版 1920×1080，封面横竖都出）。

把素材复制到工作文件夹，**原始照片、原始视频、原始录音单独存一份，永远不覆盖**。

### 2.4 声音：三条路，按顺序选

1. **HeyGen 声音克隆（agent 能直接做）**：用装好的 HyperFrames 技能里的脚本：
   ```
   node <技能目录>/hyperframes/scripts/plugin-cli.mjs --script <技能目录>/media-use/audio/scripts/heygen-voice.mjs clone 录音.wav --name "my-voice"
   ```
   成功会打印 `{"voice_id":"..."}`，记下来。也可以请用户在 HeyGen 网站上自己克隆声音，再用 `npx hyperframes media-use voices` 找到编号。克隆被拒（比如套餐不支持、名额满）时，脚本会原样打印 HeyGen 的提示，照实告诉用户。
2. **用户自己的声音克隆工具**：用户用自己能用的任何声音克隆工具，把定稿念成一个 wav 或 mp3 交给你。
3. **用户自己念稿（最真、零成本）**：稿子定了以后，用户对着手机把稿子念一遍发给你。

后两条都直接当作“配音文件”进第五步，跳过生成。

## 三、稿子（拍板点 1）

- 结构：钩子（一个人人碰到过的场景或反常识的结论）→ 为什么 → 关键事实 → 后果 → 一句能照做的建议。5 到 6 句，约 25 到 40 秒（按每秒 4 到 4.5 个字估）。
- 不做自我介绍，第一句直接抛冲突或结论；每 5 到 8 秒给一个新信息；结尾一句能照做的建议，再留一个容易引评论的问题。标题、封面大字、第一句用同一个钩子。
- 口气像跟朋友聊天：自然、轻松，好玩靠内容和画面，不靠嗓门和表情。
- 事实要查官方或一手来源，表格下面写“查到的”和出处链接。查不到的不写。
- 交稿前自审一遍：单听第一句，观众知道在讲什么、想听下一句吗？逐句念，有没有跳步、有没有一口气说不完的长句？为了“好传播”改过的地方，回头再核一次有没有夸大。
- 表格格式见 `references/script_template.md`。最后一行写明本期形象（用哪段素材、什么衣服），视频和封面都用这一身。

## 四、画面（拍板点 2）

工作文件夹建议这样分：`稿子.md`、`originals/`（用户的原始素材，只读）、`project/`（合成工程）、`cover/`（封面工程）、`frames/`（关键画面、总览图）、`output/`（成片）。

**所有 `npx hyperframes ...` 命令都在 `project/` 里运行**（封面截图在工作文件夹里运行），生成命令的 `--out` 写 `assets/` 下的路径；封面要用的图生成后再复制到 `cover/assets/`。

### 4.1 版式（模板 `references/template/gen.py`）

- 默认横版 1920×1080：数字人铺满画面，人偏右；左边按句弹出道具、大字、卡片；顶部一行小栏目名；底部字幕。
- 素材里人在正中间时，把模板的 `HOST_SHIFT` 设成 300 左右，人整体右移、左缘渐隐，给道具让位。
- 全片只用深蓝加一种红色做强调；字幕白字黑描边、居中、关键词黄色，**句末不加标点**。
- **道具用写实照片，不用代码画的简笔图形**（简笔图形显得廉价）：每个道具出一张“纯白底、单个物体、无字无标志”的产品照，再抠成透明底。
- 每一幕的主道具在该幕开始 0.1 秒内出场，不然左边会空一下。
- **人物满屏不动的镜头别超过五六秒**，用下面的手法打断：
  - 换句切景别：同一画面超过两句时，在换句处在中景和近景（放大约 1.35 倍，不超过 1.6）之间硬切。
  - 重音推镜：整条只放 1 到 2 处，放在最关键的词上。
  - 写实插图小窗：每条至少 1 段全屏写实插图（角落标“画面为示意”），插图期间人物缩到右侧小窗，停 5 到 10 秒再放大回来。
- 深色衣服配亮背景，不然“一团黑”。

### 4.2 出图

- 道具：`npx hyperframes media-use generate --type image --prompt "<描述>，纯白背景，单个物体，写实产品摄影，无文字无标志" --aspect 1:1 --out assets/props/raw/<名字>.png`。
- 全屏插图：同上，提示词写写实场景、无文字，`--aspect 16:9 --out assets/inserts/<名字>.jpg`。
- 每次先加 `--plan` 看点数。用户有自己的出图工具（比如别的 AI 出图服务）也可以用。
- 抠透明底（本机跑、免费、全平台）：`npx hyperframes remove-background assets/props/raw/<名字>.png -o assets/props/<名字>_cut.png`。
- 出图后逐张检查：手指数、左右手、有没有乱码字。提示词不写“夸张”一类的词。
- **要出用户本人的新形象图时**（比如换个场景）：参考图只放用户的原始照片，`--model gpt-image-2.6 --reference <原始照片>`，一次把场景、衣服说完；不满意就从原始照片重来，**不要拿上一张生成图接着改**，连改几轮脸会越来越像蜡像。出图后和原始照片并排看，脸对不上就重出。没必要时直接用用户的原始照片或视频截帧。

### 4.3 关键画面和总览图

1. 新建 `project/`，复制 `references/template/` 里的 `gen.py` 和 `hyperframes.json`。`project/assets/` 里放：`host.png`（用户照片，或用户视频里一帧正脸画面：`ffmpeg -ss 2 -i ../originals/视频.mp4 -frames:v 1 assets/host.png`）、`fonts/zh.ttf`（中文字体，推荐开源的思源黑体 Noto Sans SC，到 Google Fonts 下载）、`props/`、`inserts/`、`sfx/`（从装好的 HyperFrames 技能目录 `media-use/audio/assets/sfx/` 复制）。
2. 改 `gen.py` 顶部“要改的部分”：栏目名、`LINES`（此时还没有配音，按每秒 4 到 4.5 个字估时间）、`CUTS`、`PUSHES`、`INSERTS`、`SFX`；再改下面 HTML 里各幕（`sc1`、`sc2`……）的道具和大字，以及脚本里对应的动画。模板里的咖啡示例整段换成本期内容。**句数变了要同步改各幕**：每一幕用 `S[i]` 取第 i 句的开始时间（从 0 数），多的幕删掉，少的照样子补；被全屏插图盖住的那句可以不放道具。
3. 在 `project/` 里：`python3 gen.py` → `npx hyperframes check`（结构类 error 要清零；“建议拆成子文件”、对比度一类的提示可以不管；Layout 里“文字被遮挡”的提示逐条看截图判断：栏目名被全屏插图盖住、印章压在人物上是有意的，可以不管，字幕或大字真被挡住就要改）→ `npx hyperframes snapshot --at <开头,中段,结尾的秒数> --no-end`，截图在 `.hyperframes/artifacts/snapshots/` 下一个随机编号的子文件夹里，取最新的那个。模板页面从网上加载动画库（gsap），截图和渲染时电脑要联网。
4. 封面先做好（第七节），再拼总览图：`python3 <本技能文件夹>/references/tools/overview.py 画面1.png 画面2.png 画面3.png 横版封面.png 竖版封面.png frames/总览.png`，打开给用户看。

## 五、配音

1. 生成（走 2.4 的第 1 条时）：`npx hyperframes media-use generate --type voice --script "<全部台词>" --voice <voice_id> --out assets/vo_raw.mp3`。用户自己给的配音文件，复制成 `assets/vo_raw.mp3`（或 .wav）。先用一句短话试听，用户觉得像再整段做。台词里的数字、单位、英文按想要的读法写成汉字。
2. 太慢可以加速 1.05 到 1.1 倍：`ffmpeg -i assets/vo_raw.mp3 -filter:a atempo=1.1 assets/vo.wav`；不加速就直接转：`ffmpeg -i assets/vo_raw.mp3 assets/vo.wav`。
3. **逐字对稿**：在 `project/` 里运行 `npx hyperframes transcribe assets/vo.wav --model large-v3 --language zh`（这个模型第一次要下载约 3GB；机器慢或硬盘紧就用 `--model small --language zh`；一定要带 `--language`，不带会被翻成英文），会写出 `assets/transcript.json`。**转写要用本机的 whisper-cpp**：没装时命令会提示安装（macOS 上走 Homebrew），先告诉用户“要装一个语音识别小工具，用来核对配音有没有念错”，同意再装。用户不想装：把配音发给用户自己听一遍确认没念错，每句起止时间用 `ffmpeg -i assets/vo.wav -af silencedetect=noise=-35dB:d=0.25 -f null -` 找句间停顿来定。再把定稿一句一行存成 `稿子.txt`，运行 `python3 <本技能文件夹>/references/tools/align_lines.py 稿子.txt assets/transcript.json`：它逐句标出对不上的字，并给出每句起止时间，直接贴回 `gen.py` 的 `LINES`。
4. 同音字、繁体字（转写写错字但读音对）不算念错。**可疑的地方单独切出来验**：`ffmpeg -ss <开始> -to <结束> -i assets/vo.wav 片段.wav`，再单独转写一次；还拿不准就把这个几秒的小片段发给用户听。确认真念错了，改写法重新生成那一句或整段。

## 六、数字人

- 用用户的数字分身：`npx hyperframes media-use generate --type avatar --avatar <look_id> --audio assets/vo.wav --aspect 16:9 --prompt "<见下>" --out assets/host.mp4`
- 用照片：把上面的 `--avatar <look_id>` 换成 `--photo assets/host.png`。
- 提示词用这句防死板的：`Speaks to camera like a real relaxed host chatting with a friend. Natural subtle head turns, blinks and facial expressions, occasional small low hand movements, variable conversational rhythm, no repeated hand poses, no dramatic gestures, camera and background stable.` **不写 exaggerated、expressive**，会让口型发飘。
- 引擎：默认 `heygen-avatar-6`；想省点数加 `--model heygen-avatar-6-turbo` 或 `--model avatar_iv`。先 `--plan` 报点数，用户同意再跑。账号不支持 Avatar 6 时，按 HyperFrames 的提示换 `avatar_iv`，并告诉用户。
- 省钱做法：只让开头和结尾几句露脸，中间用画外音配插图。把配音按句间停顿切段（前后各留 0.1 秒），每段单独生成，段太短（不到 2 秒）并到相邻段。模板默认只放一条 `host.mp4`；分段时在 `gen.py` 的 `hostwrap` 里每段加一个 `<video class="clip hostlayer">`（各自带 id、`muted`，`data-start` 对准这段在配音里的开始时间，`data-duration` 写这段时长），其余时间用全屏插图或画外音画面盖住。
- 做完截最后一帧：`ffmpeg -sseof -0.1 -i assets/host.mp4 -frames:v 1 assets/host_last.png`。
- **检查**：截几帧看嘴在不在动、有没有突然推镜头压到左侧道具；有问题先查原因，只重做一次。

## 七、封面（在拍板点 2 之前做好）

1. 新建 `cover/`，复制 `references/cover/` 里的 `cover.py` 和 `hyperframes.json`。`cover/assets/` 里放：`fonts/zh.ttf`、`person.png`、`bg_h.png`、`bg_v.png`、`prop.png`（可选）。
2. 人像：从**用户的原始照片或原始视频截帧**里挑一张表情合适的，抠成透明底：`npx hyperframes remove-background ../originals/原图.png -o ../cover/assets/person.png`。和正片同一身衣服。表情别每期都用张嘴惊讶，换着来。
3. 背景：出一张和话题相关、“无人无字”的场景图（第四节的出图命令，在 `project/` 里生成后复制到 `cover/assets/bg_h.png`，竖版可以复制同一张为 `bg_v.png`）。道具要一眼看得懂，别放白纸这类空道具。
4. 改 `cover.py` 的 `EP`：横版左右两个大字、竖版两行大字（第一行最多 4 个字）、红色小标签。`python3 cover.py` 生成 `cover_h`、`cover_v`、`cover_43`、`cover_34` 四个文件夹，各截一张：`npx hyperframes snapshot cover/cover_h --at 0.5 --no-end`，截图在该文件夹的 `.hyperframes/artifacts/snapshots/` 下最新的子文件夹里，复制到 `frames/` 并改名（如 `frames/cover_h.png`、`frames/cover_v.png`）。

## 八、合成和交付（拍板点 3）

1. `project/assets/` 里补齐 `vo.wav`、`host.mp4`、`host_last.png`，配乐放 `music/bed.mp3`：免费的可以从 HeyGen 曲库找（`npx hyperframes media-use resolve --type bgm --intent "light playful acoustic, no vocals" --project .`，登录后可用，它打印出的文件复制成 `assets/music/bed.mp3`），或生成一段（`npx hyperframes media-use generate --type music --prompt "light playful acoustic, no vocals" --seconds 30 --out assets/music/bed.mp3`，花点数）。配乐音量 0.10 左右。
2. 把对稿得到的 `LINES` 贴进 `gen.py`，动画时刻对准关键词出现的那一刻（比如印章砸在说出关键词时），`SFX` 对准动作。
3. `python3 gen.py` → `npx hyperframes check`（标准同 4.3）→ 截 6 到 8 帧看：嘴在动、道具和字幕对得上时间、字不挡脸和手。
4. 渲染（在 `project/` 里，本机、免费）：`npx hyperframes render --fps 30 -q delivery -o ../output/成片.mp4`。
5. **出片检查**：文件有声音（`ffmpeg -i 成片.mp4 -af volumedetect -f null -`，平均音量不该是 -91 dB 这种静音值）；时长对；抽几帧看口型在动。**每个音频元素都必须有 id**，模板已经带了，自己加的也要带，没 id 的声音渲染时会被丢掉。
6. 加封面（在工作文件夹里）：`python3 <本技能文件夹>/references/tools/add_cover.py output/成片.mp4 frames/cover_h.png output/成片_带封面.mp4`（片头放 0.5 秒封面并嵌成缩略图；竖版成片配竖版封面）。
7. 交给用户：打开带封面的成片，报时长和本条一共花了多少点（分项）。

## 九、发布（用户亲手做）

- 你可以帮写标题、简介、话题标签，但**上传和点“发布”由用户自己做**。
- 平台有“AI 生成内容”标注的，**如实勾选**。
- 只用自己的脸和声音，或已获明确授权的。
- 不要用数字人冒充医生、法律或理财方面的持证专业人士，给医疗、法律、理财建议；讲到这类话题时只讲公开事实，并提示观众咨询专业人士。

## 十、常见卡点

- `auth status` 显示没登录：重新 `npx hyperframes auth login`，请用户在弹出的页面登录。
- 生成报余额或套餐不够：照原样告诉用户，停下来等用户决定，不要自己换便宜方案、不要删减内容。
- 渲染出来没声音：查音频元素有没有 id、`vo.wav` 路径对不对。
- 中文字显示成方框：`assets/fonts/zh.ttf` 没放或文件名不对。
- 转写出来是英文：没带 `--language zh`，或用了 `.en` 结尾的模型。
- 更多见 `references/lessons.md`。
