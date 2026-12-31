"""Offline Python CLI companion for av-inspector (uses only cv2, numpy, scipy, PIL)."""
import argparse
import json
import sys
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy.signal import find_peaks


def analyze_video_motion(video_path: Path, sample_fps: float = 3.0):
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {video_path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration = total / fps if fps > 0 else 0.0
    step = max(1, int(round(fps / sample_fps)))

    prev = None
    times, motions, thumbs = [], [], []
    idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if idx % step == 0:
            t = idx / fps
            small = cv2.cvtColor(cv2.resize(frame, (160, 90)), cv2.COLOR_BGR2GRAY)
            diff = float(np.mean(np.abs(small.astype(np.float32) - prev))) / 255.0 if prev is not None else 0.0
            prev = small.astype(np.float32)
            times.append(round(t, 2))
            motions.append(round(diff, 5))
            thumbs.append((t, frame.copy()))
        idx += 1
    cap.release()
    return duration, times, motions, thumbs


def analyze_wav(wav_path: Path, bin_sec: float = 0.1):
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        nch = wf.getnchannels()
        raw = wf.readframes(wf.getnframes())
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if nch > 1:
        data = data.reshape(-1, nch).mean(axis=1)
    win = max(1, int(sr * bin_sec))
    rms, times = [], []
    for s in range(0, len(data), win):
        seg = data[s:s + win]
        if len(seg) < win // 2:
            break
        rms.append(float(np.sqrt(np.mean(seg ** 2))))
        times.append(round(s / sr, 2))
    return times, rms


def save_contact_sheet(events, thumbs, out_path: Path, cols: int = 4):
    if not events:
        return
    tw, th = 320, 180
    rows = (len(events) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 28)), (15, 23, 32))
    draw = ImageDraw.Draw(sheet)
    for i, ev in enumerate(events):
        t = ev["t"]
        _, best = min(thumbs, key=lambda pair: abs(pair[0] - t))
        rgb = cv2.cvtColor(cv2.resize(best, (tw, th)), cv2.COLOR_BGR2RGB)
        r, c = divmod(i, cols)
        sheet.paste(Image.fromarray(rgb), (c * tw, r * (th + 28)))
        draw.text((c * tw + 8, r * (th + 28) + th + 6), f"#{i+1}  {t:.2f}s  score={ev['score']:.2f}", fill=(240, 248, 255))
    sheet.save(out_path)


def main():
    ap = argparse.ArgumentParser(description="Analyze video motion + optional WAV audio peaks")
    ap.add_argument("video", type=Path, help="Input video file (.mp4/.mov/.avi)")
    ap.add_argument("--wav", type=Path, default=None, help="Optional extracted WAV audio file")
    ap.add_argument("--out", type=Path, default=Path("av_report"), help="Output directory")
    ap.add_argument("--min-gap", type=float, default=1.0, help="Minimum gap between events (sec)")
    ap.add_argument("--prominence", type=float, default=0.015, help="Peak prominence threshold")
    args = ap.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    duration, times, motions, thumbs = analyze_video_motion(args.video)
    arr = np.array(motions, dtype=np.float32)
    dist = max(1, int(args.min_gap * 3.0))
    peaks, _ = find_peaks(arr, distance=dist, prominence=args.prominence)
    events = [{"num": i + 1, "t": times[p], "score": float(arr[p])} for i, p in enumerate(peaks[:12])]

    audio_info = None
    if args.wav and args.wav.exists():
        at, arms = analyze_wav(args.wav)
        aarr = np.array(arms, dtype=np.float32)
        apeaks, _ = find_peaks(aarr, distance=max(1, int(args.min_gap * 10)), prominence=float(np.mean(aarr) * 0.8 + 1e-4))
        audio_info = [{"t": at[p], "rms": round(float(aarr[p]), 4)} for p in apeaks[:12]]

    report = {
        "video": str(args.video),
        "duration_sec": round(duration, 2),
        "motion_events": events,
        "audio_peaks": audio_info,
    }
    (args.out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    save_contact_sheet(events, thumbs, args.out / "contact_sheet.png")
    print(f"Done: {args.out / 'report.json'} ({len(events)} motion events)")


if __name__ == "__main__":
    sys.exit(main())
