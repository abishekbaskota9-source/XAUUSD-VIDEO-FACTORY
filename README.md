# XAUUSD Video Factory

A free GitHub Actions workflow that renders a vertical 9:16 XAUUSD educational motion-graphics video as an MP4. It uses Python, Pillow and FFmpeg; it does **not** call paid AI-video APIs.

## Generate a video

1. Open **Actions** in this repository.
2. Select **Generate XAUUSD video**.
3. Click **Run workflow**.
4. Optionally change the title, capital, and maximum risk.
5. Open the completed run and download the `xauusd-video` artifact.

Default example values: capital **$3,573.280** and maximum risk **$5 per trade**.

## Accuracy note

The candlestick animation is illustrative motion graphics, not live market data. It contains no fabricated live price, technical levels, or buy/sell signal. Verify all market data and review the script before publishing market commentary.

## Local rendering

Requires Python 3.11, Pillow, and FFmpeg installed and available on PATH:

```bash
python -m pip install -r requirements.txt
python src/render_video.py --output xauusd-weekly-preparation.mp4
```

This template renders silent video with on-screen text. It does not generate AI voiceover.
