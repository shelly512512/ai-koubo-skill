#!/usr/bin/env python3
"""配音对稿 + 拿每句起止时间。只用 Python 标准库，任何系统都能跑。

用法：
  python3 align_lines.py <稿子.txt> <transcript.json> [--out lines.json]

  稿子.txt         定稿台词，一句一行（空行忽略）
  transcript.json  配音转写结果，带逐字或逐词时间。支持这几种格式：
                   [{"text","start","end"}, ...]、{"words":[...]}、{"segments":[{"words":[...]}]}
                   （HyperFrames 的 transcribe 命令写出的 assets/transcript.json 可以直接用）

输出：
  1. 逐句对稿：每句标出转写里少了的字、多了的字。同音字（转写写错字但读音对）不算念错，
     但“可疑”的地方要把那一小段音频单独切出来听（见 SKILL.md）。
  2. 每句的 (开始, 结束) 时间，直接贴进 gen.py 的 LINES。
"""
import json, re, sys, difflib

PUNCT = re.compile(r"[\s，。、！？；：“”‘’（）《》〈〉【】…—\-,.!?;:'\"()\[\]<>/]+")

def clean(s):
    s = re.sub(r"<[^>]+>", "", s)          # 去掉 <b> 之类的标记
    return PUNCT.sub("", s)

def load_words(path):
    d = json.load(open(path, encoding="utf-8"))
    if isinstance(d, dict):
        if "words" in d: d = d["words"]
        elif "segments" in d: d = [w for seg in d["segments"] for w in seg.get("words", [])]
        else: raise SystemExit("看不懂这个 transcript.json 的格式")
    out = []
    for w in d:
        t = w.get("text", w.get("word", ""))
        if "start" in w and "end" in w and t:
            out.append((str(t), float(w["start"]), float(w["end"])))
    if not out: raise SystemExit("transcript.json 里没有带时间的词")
    return out

def main():
    args = sys.argv[1:]
    if len(args) < 2: raise SystemExit(__doc__)
    out_path = None
    if "--out" in args:
        i = args.index("--out"); out_path = args[i + 1]; args = args[:i] + args[i + 2:]
    lines = [l.strip() for l in open(args[0], encoding="utf-8") if l.strip()]
    words = load_words(args[1])

    # 转写按字展开，每个字分到所在词的一段时间
    chars, times = [], []
    for t, a, b in words:
        c = clean(t)
        for k, ch in enumerate(c):
            chars.append(ch)
            times.append((a + (b - a) * k / len(c), a + (b - a) * (k + 1) / len(c)))
    heard = "".join(chars)

    script_chars, owner = [], []
    for li, l in enumerate(lines):
        for ch in clean(l):
            script_chars.append(ch); owner.append(li)
    script = "".join(script_chars)

    sm = difflib.SequenceMatcher(None, script, heard, autojunk=False)
    match = [None] * len(script)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            match[blk.a + k] = blk.b + k

    problems = {i: [] for i in range(len(lines))}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal": continue
        li = owner[min(i1, len(owner) - 1)]
        problems[li].append(f"稿子「{script[i1:i2]}」↔ 听到「{heard[j1:j2]}」")

    result, prev_end = [], 0.0
    print("==== 逐句对稿 ====")
    for li, l in enumerate(lines):
        idx = [match[k] for k in range(len(script)) if owner[k] == li and match[k] is not None]
        if idx:
            start, end = times[min(idx)][0], times[max(idx)][1]
        else:
            start, end = prev_end, prev_end
        result.append([round(start, 2), round(end, 2), l])
        prev_end = end
        flag = "  OK" if not problems[li] else "  ⚠ " + "；".join(problems[li])
        print(f"{li + 1}. [{start:6.2f} - {end:6.2f}] {l}\n   {flag}")

    # 让每句从上一句结束处接上，画面不留空档
    for i in range(1, len(result)):
        result[i][0] = result[i - 1][1] = round((result[i - 1][1] + result[i][0]) / 2, 2)
    result[0][0] = 0.0
    print("\n==== 贴进 gen.py 的 LINES（字幕句末标点记得删掉）====")
    for s, e, l in result:
        print(f'    ({s:.2f}, {e:.2f}, "{l}"),')
    if out_path:
        json.dump(result, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("已写入", out_path)

if __name__ == "__main__":
    main()
