#!/usr/bin/env python3
"""拍板点 2 的总览图：上排 3 张关键画面，下排横版封面 + 竖版封面，拼成一张图给用户看。需要 ffmpeg。

用法：python3 overview.py <关键画面1> <关键画面2> <关键画面3> <横版封面> <竖版封面> <输出.png>
"""
import subprocess, sys

def main():
    if len(sys.argv) != 7: raise SystemExit(__doc__)
    f1, f2, f3, ch, cv, out = sys.argv[1:]
    # 上排每张 640x360；下排横封面 1280x720，竖封面 405x720；中间留白
    fc = ("[0:v]scale=640:360,setsar=1[a];[1:v]scale=640:360,setsar=1[b];[2:v]scale=640:360,setsar=1[c];"
          "[a]pad=660:380:10:10:white[a2];[b]pad=660:380:10:10:white[b2];[c]pad=660:380:10:10:white[c2];"
          "[a2][b2][c2]hstack=inputs=3[top];"
          "[3:v]scale=1280:720,setsar=1,pad=1300:740:10:10:white[h];"
          "[4:v]scale=405:720,setsar=1,pad=680:740:10:10:white[v];"
          "[h][v]hstack=inputs=2[bot];"
          "[top][bot]vstack=inputs=2[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f1, "-i", f2, "-i", f3, "-i", ch, "-i", cv,
                    "-filter_complex", fc, "-map", "[o]", "-frames:v", "1", out], check=True)
    print("ok", out)

if __name__ == "__main__":
    main()
