# 数字人口播视频：交给你的 AI，带你做出自己的那一条

这是一份写给 AI 助手看的“做法说明”（技能）。把这个文件夹交给你电脑上能跑命令的 AI 助手（比如 Claude Code、Codex 这一类），它会一步步带你做出一条**用你自己的脸、你自己的声音**出镜的口播短视频。

## 它怎么做

1. **稿子**：AI 帮你起草，一句一行，每句配什么画面写在旁边。你只管核对事实。
2. **声音**：你录半分钟自己说话，AI 用你的声音念稿。也可以直接自己念一遍。
3. **脸**：对着手机说几分钟话传上去，它替你出镜；或者给一张正面照片。
4. **剪辑**：字幕、配图、封面一次合成。

全程你只看三眼：**稿子、画面、成片**。每次要花钱之前，AI 会先告诉你大概多少，你点头才做。

## 你要准备什么

- 一台电脑（Mac、Windows、Linux 都行），装了能跑命令的 AI 助手。
- 一个 HeyGen 账号（数字人和声音用它）。生成要点数，**价格以官网为准**，付费由你自己决定、自己操作。合成渲染在你电脑上跑，不花钱。最花点数的是数字人，按秒算，片子越长越贵；想省就只让开头和结尾露脸，中间用配图加画外音。AI 会先给你看一张画面总览图，你满意了才去做花钱的那一步。
- 素材：一段半分钟到一分钟的自己说话的录音；一段对着手机说几分钟话的视频，或者一张正面半身照。
- 一个想讲的话题。

缺的软件（Node.js、FFmpeg、HyperFrames）AI 会检查，问过你再装。

## 怎么用

1. 把整个文件夹下载到电脑上（页面右上角绿色的 Code 按钮，选 Download ZIP，解压）。
2. 对你的 AI 助手说：**“读一下这个文件夹里的 SKILL.md，按它带我做一条口播视频，话题是 ×××。”**
   （如果你的助手支持安装技能，也可以把这个文件夹装成技能，以后直接说“做口播视频”。）
3. 第一次做，连装软件带熟悉流程，留出一两个小时；做熟以后一条大约半小时。
4. 跟着它走：它会让你登录账号、交素材、在三个地方拍板。注册、付款、登录、上传自己的视频、最后发布，这几件事需要你本人来点。

## 几条规矩

- 只用你自己的脸和声音，或者拿到本人明确同意的。
- 发布时，平台有“AI 生成内容”标注的，如实勾选。
- 不要用数字人冒充医生、法律或理财方面的持证专业人士给建议。

## 文件夹里有什么

- `SKILL.md`：给 AI 看的完整流程。
- `references/`：画面模板、封面模板、对稿和加封面的小工具、经验清单、稿子示例。

---

**English summary.** A skill for coding agents (Claude Code, Codex and similar). Hand this folder to your agent and it walks you through making a short talking-head video with your own AI avatar and your own cloned voice: script, voice, avatar, then an automatic edit with captions, B-roll and covers. You approve three times: script, key frames, final cut. It uses HyperFrames (open source, renders locally for free) and a HeyGen account for avatar and voice generation, which costs credits; you handle sign-up, payment, sign-in and publishing yourself.
