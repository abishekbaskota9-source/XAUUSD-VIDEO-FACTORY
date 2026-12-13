import argparse
import math
import os
import random
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SECONDS = 1080, 1920, 24, 15

def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def centered(draw, xy, text, fnt, fill):
    draw.text(xy, text, font=fnt, fill=fill, anchor="mm")

def render_frame(t, title, capital, risk):
    # Build a vertical gradient as a 1-pixel strip, then scale it efficiently.
    strip = Image.new("RGB", (1, H))
    strip.putdata([(5, int(7 + 10 * y / H), min(40, int(23 + 10 * y / H))) for y in range(H)])
    im = strip.resize((W, H))
    d = ImageDraw.Draw(im, "RGBA")

    # Background grid.
    for x in range(48, W, 82):
        d.line((x, 500, x, 1430), fill=(80, 110, 145, 24), width=1)
    for y in range(520, 1430, 82):
        d.line((40, y, W-40, y), fill=(80, 110, 145, 24), width=1)

    gold = (238, 188, 86, 255)
    white = (242, 245, 250, 255)
    muted = (154, 170, 190, 255)
    centered(d, (W//2, 150), "AI GLOBAL MARKET CONNECT NEPSE", font(28, True), gold)
    centered(d, (W//2, 255), title.upper(), font(58, True), white)
    centered(d, (W//2, 335), "GOLD / US DOLLAR  •  XAUUSD", font(28, True), muted)
    d.line((90, 405, W-90, 405), fill=(238,188,86,130), width=2)

    # Capital and risk cards.
    cards = [(75, 455, 515, 655), (565, 455, 1005, 655)]
    for box in cards:
        d.rounded_rectangle(box, radius=28, fill=(18, 28, 48, 235), outline=(238,188,86,150), width=2)
    centered(d, (295, 510), "TRADING CAPITAL", font(25, True), muted)
    centered(d, (295, 585), "$" + capital, font(43, True), gold)
    centered(d, (785, 510), "MAXIMUM RISK", font(25, True), muted)
    centered(d, (785, 585), "$" + risk + " / TRADE", font(39, True), gold)

    # Illustrative candlestick chart, moving gently over time.
    chart_top, chart_bottom = 760, 1330
    d.rounded_rectangle((55, 720, 1025, 1380), radius=26, fill=(9, 17, 32, 210), outline=(75,96,125,120), width=2)
    centered(d, (W//2, 765), "ILLUSTRATIVE PRICE ACTION — NOT LIVE DATA", font(22, True), muted)
    rng = random.Random(41)
    values = [0.48]
    for i in range(47):
        values.append(max(0.12, min(0.88, values[-1] + rng.uniform(-0.065, 0.065))))
    drift = int(t * 2.5) % 8
    for i in range(44):
        idx = min(i + drift, len(values)-2)
        x = 95 + i * 20
        o = values[idx]
        c = values[idx+1]
        wiggle = rng.uniform(0.015, 0.07)
        hi, lo = max(o,c)+wiggle, min(o,c)-wiggle
        y_o = chart_bottom - o * (chart_bottom-chart_top)
        y_c = chart_bottom - c * (chart_bottom-chart_top)
        y_h = chart_bottom - min(0.96,hi) * (chart_bottom-chart_top)
        y_l = chart_bottom - max(0.04,lo) * (chart_bottom-chart_top)
        color = (40, 205, 145, 255) if c >= o else (239, 91, 91, 255)
        d.line((x+6, y_h, x+6, y_l), fill=color, width=3)
        top, bottom = min(y_o,y_c), max(y_o,y_c)
        d.rectangle((x, top, x+12, max(top+5,bottom)), fill=color)

    # Bottom editorial messages.
    centered(d, (W//2, 1475), "WAIT FOR MONDAY CONFIRMATION", font(38, True), gold)
    centered(d, (W//2, 1550), "Confirm trend • Read price action • Manage risk", font(25), white)
    d.line((90, 1630, W-90, 1630), fill=(238,188,86,120), width=2)
    centered(d, (W//2, 1710), "PROTECT YOUR CAPITAL.", font(40, True), white)
    centered(d, (W//2, 1770), "TRADE WITH DISCIPLINE.", font(40, True), gold)
    centered(d, (W//2, 1860), "Educational content only • No investment recommendation", font(19), muted)
    return im

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", default="XAUUSD Weekly Preparation")
    parser.add_argument("--capital", default="3,573.280")
    parser.add_argument("--risk", default="5")
    parser.add_argument("--output", default="xauusd-weekly-preparation.mp4")
    args = parser.parse_args()

    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
           "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast",
           "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
           args.output]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for frame_no in range(FPS * SECONDS):
            frame = render_frame(frame_no / FPS, args.title, args.capital, args.risk)
            proc.stdin.write(frame.tobytes())
            if frame_no % FPS == 0:
                print(f"Rendering: {frame_no // FPS}/{SECONDS}s", flush=True)
        proc.stdin.close()
        code = proc.wait()
        if code:
            raise RuntimeError(f"FFmpeg exited with status {code}")
    except Exception:
        if proc.poll() is None:
            proc.kill()
        raise
    print(f"Created {args.output}")

if __name__ == "__main__":
    main()
