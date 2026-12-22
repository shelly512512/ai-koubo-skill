#!/usr/bin/env python3
"""给成片加封面：片头放 0.5 秒封面图（很多平台默认拿第一帧当封面），同时把封面嵌成文件缩略图。
需要 ffmpeg 和 ffprobe。横版、竖版都行（按成片的尺寸缩放封面）。原片保留不动。

用法：python3 add_cover.py <成片.mp4> <封面.png或.jpg> <输出_带封面.mp4>
"""
import json, os, subprocess, sys

def run(cmd):
    subprocess.run(cmd, check=True)

def main():
    if len(sys.argv) != 4: raise SystemExit(__doc__)
    src, cov, out = sys.argv[1:]
    info = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", src],
        capture_output=True, text=True, check=True).stdout)["streams"][0]
    w, h = info["width"], info["height"]
    tmp = os.path.splitext(out)[0] + "_tmp.mp4"
    fc = (f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},format=yuv420p,setsar=1,fps=30[cv];"
          "anullsrc=r=48000:cl=stereo,atrim=0:0.5[ca];"
          "[1:v]fps=30,format=yuv420p,setsar=1[mv];[1:a]aresample=48000,aformat=channel_layouts=stereo[ma];"
          "[cv][ca][mv][ma]concat=n=2:v=1:a=1[v][a]")
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", "0.5", "-framerate", "30", "-i", cov, "-i", src,
         "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-preset", "slow",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", tmp])
    run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", cov, "-map", "0", "-map", "1", "-c", "copy",
         "-c:v:1", "png", "-disposition:v:1", "attached_pic", out])
    os.remove(tmp)  # 只删本脚本自己生成的中间文件
    print("ok", out)

if __name__ == "__main__":
    main()
