# AI Look Remover

**Free color grading tool that removes the "AI look" from AI-generated video.**

AI video (MiniMax, Kling, Veo, Sora, Wan, Runway, Seedance…) tends to come out too clean: deep crushed blacks, punchy contrast, over-saturated colour, plastic skin. Real film looks softer. AI Look Remover is a small local web app that lets you grade it back to a real-camera look, with a live before/after split, and export the result with ffmpeg.

Everything runs on your own computer. Nothing is uploaded anywhere.

## Features

- **Live before / after** — drag the white divider across the frame.
- **Reference match** — upload a still from a real film and the clip's black, shadow, mid, light and highlight points are matched to it, per colour channel. Plain image statistics, no AI.
- **Presets** — a few starting looks (Balanced, Faded film, Neutral real, Deep blacks…), plus your own saved presets.
- **Manual sliders** — exposure, contrast, gamma, black lift, white level, S-curve, saturation, shadow / mid / highlight colour balance, soften, film grain.
- **Export** — renders the full clip with ffmpeg (H.264, CRF 18, audio kept). Photos work too.
- **Copy the ffmpeg filter** — every slider maps 1:1 to an ffmpeg `-vf` filter, so you can reuse the exact grade in your own scripts or batch jobs.

## Requirements

- [Python 3](https://www.python.org/downloads/) (no extra packages)
- [ffmpeg](https://ffmpeg.org/download.html) on your PATH (needed for Export only)
  - Windows: `winget install Gyan.FFmpeg`
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`
- A modern browser (Chrome, Edge, Firefox, Safari)

## Quick start

**Windows:** double-click `Start AI Look Remover.bat`. Your browser opens at `http://127.0.0.1:8777/`. Keep the black window open while you work; close it to stop.
Tip: drag a video onto the `.bat` file to open the app with that video already loaded.

**macOS / Linux:**

```bash
chmod +x start.sh
./start.sh                # or: ./start.sh my_clip.mp4
```

**Manual:** `python server.py --port 8777 [--src my_clip.mp4]`, then open `http://127.0.0.1:8777/`.

## How to use

1. Drop a video or photo onto the page (or use the file button).
2. Pick a preset, or upload a reference still under **Reference match**.
3. Fine-tune with the sliders. Drag the divider to compare with the original.
4. Click **Export graded video**. Files are saved in the `exports/` folder and downloaded by the browser.
5. Like the look? **Save current as…** keeps it under *My presets* (stored in `presets.json`).

## Tips for reference matching

- Pick a still with **the same kind of light** as your shot: fluorescent interior ↔ fluorescent interior, daylight exterior ↔ daylight exterior. A dark, moody still on a bright scene will just look gloomy.
- When you load a reference the sliders reset to **Original**, so you see the pure match. Add a preset on top only if you want.
- The match also sets saturation from the still. If a character has a signature colour (bright hair, a red dress) and it looks washed out, push **Saturation** back up.
- Letterbox / pillarbox black bars on the still are ignored automatically.
- Use **Match strength** to blend between the original and the full match.

## How it works

- The page shows a WebGL preview of the grade in real time.
- Reference match samples frames across the clip, builds per-channel histograms for the clip and the still, and maps the 2 / 25 / 50 / 75 / 98 percentiles of one onto the other with piecewise-linear curves, plus a saturation factor from the average chroma.
- Export sends the same filter chain to ffmpeg (`lutrgb`, `eq`, `curves`, `colorbalance`, `gblur`, `noise`), so the file matches the preview.

## License

MIT. Use it, change it, ship it.
