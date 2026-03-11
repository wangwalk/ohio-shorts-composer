#!/usr/bin/env python3
"""
Beat Timestamp Extractor for Ohio Shorts Composer

Extracts beat timestamps from a BGM audio file using librosa,
outputs frame numbers and timestamps ready for Remotion.

Usage:
    python fetch_beats.py "bgm.mp3"
    python fetch_beats.py "bgm.mp3" --fps 30 --duration 30 --output beats.json
    python fetch_beats.py "bgm.mp3" --intensity chaotic

Install dependencies:
    pip install librosa soundfile numpy

Intensity modes:
    mild     — cut on every beat (1x BPM)
    medium   — cut on every beat + strong offbeats (1.5x BPM)
    chaotic  — cut on every half-beat (2x BPM)
"""

import argparse
import json
import sys
from pathlib import Path

try:
    import librosa
    import numpy as np
except ImportError:
    print("Error: Required libraries not installed.")
    print("Run: pip install librosa soundfile numpy")
    sys.exit(1)


def extract_beats(
    audio_path: str,
    fps: int = 30,
    duration: float = None,
    intensity: str = "mild",
) -> dict:
    """
    Extract beat timestamps and frame numbers from audio file.

    Args:
        audio_path: Path to audio file (mp3, wav, etc.)
        fps: Target video frame rate
        duration: Clip duration in seconds (trims output to this length)
        intensity: Cut frequency — 'mild', 'medium', or 'chaotic'

    Returns:
        dict with beats list, tempo, and metadata
    """
    print(f"Loading audio: {audio_path}")
    y, sr = librosa.load(audio_path, duration=duration)

    # Detect tempo and beat frames
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    beat_times = librosa.frames_to_time(beat_frames, sr=sr)

    # Detect onsets for finer resolution (used in chaotic/medium mode)
    onset_frames = librosa.onset.onset_detect(y=y, sr=sr, units="frames")
    onset_times = librosa.frames_to_time(onset_frames, sr=sr)

    # Apply intensity mode
    if intensity == "mild":
        cut_times = beat_times
    elif intensity == "medium":
        # Interleave beats and strong onsets
        all_times = np.sort(np.unique(np.concatenate([beat_times, onset_times])))
        # Keep only times that are at least half a beat apart
        half_beat = 30.0 / float(tempo)
        filtered = [all_times[0]]
        for t in all_times[1:]:
            if t - filtered[-1] >= half_beat:
                filtered.append(t)
        cut_times = np.array(filtered)
    elif intensity == "chaotic":
        # Every half-beat
        half_beat = 30.0 / float(tempo)
        max_time = beat_times[-1] if len(beat_times) > 0 else (duration or len(y) / sr)
        cut_times = np.arange(0, max_time, half_beat)
    else:
        cut_times = beat_times

    # Trim to duration if specified
    if duration:
        cut_times = cut_times[cut_times <= duration]

    # Build output
    beats = []
    for i, t in enumerate(cut_times):
        frame = int(round(t * fps))
        duration_to_next = (
            float(cut_times[i + 1] - t) if i < len(cut_times) - 1 else 0.5
        )
        beats.append({
            "index": i,
            "time_seconds": round(float(t), 4),
            "frame": frame,
            "duration_seconds": round(duration_to_next, 4),
            "duration_frames": int(round(duration_to_next * fps)),
        })

    # Detect sections (intro / buildup / drop / outro) by energy
    hop_length = 512
    rms = librosa.feature.rms(y=y, hop_length=hop_length)[0]
    rms_times = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop_length)
    rms_mean = float(np.mean(rms))
    rms_peak = float(np.max(rms))
    drop_threshold = rms_mean + (rms_peak - rms_mean) * 0.6

    sections = []
    in_drop = False
    drop_start = None
    for t, r in zip(rms_times, rms):
        if duration and t > duration:
            break
        if r >= drop_threshold and not in_drop:
            in_drop = True
            drop_start = round(float(t), 2)
        elif r < drop_threshold and in_drop:
            in_drop = False
            sections.append({
                "type": "drop",
                "start": drop_start,
                "end": round(float(t), 2),
            })

    return {
        "audio_file": str(Path(audio_path).name),
        "tempo_bpm": round(float(tempo), 2),
        "fps": fps,
        "intensity": intensity,
        "total_beats": len(beats),
        "total_duration_seconds": round(float(cut_times[-1]), 2) if len(cut_times) > 0 else 0,
        "drops": sections,
        "beats": beats,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Extract beat timestamps for Ohio Shorts Remotion compositions.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python fetch_beats.py bgm.mp3
    python fetch_beats.py bgm.mp3 --fps 30 --duration 30 --intensity chaotic
    python fetch_beats.py bgm.mp3 --output beats.json
        """,
    )
    parser.add_argument("audio", help="Path to audio file (mp3, wav, flac, etc.)")
    parser.add_argument("--fps", type=int, default=30, help="Video frame rate (default: 30)")
    parser.add_argument("--duration", type=float, default=None, help="Trim to N seconds")
    parser.add_argument(
        "--intensity",
        choices=["mild", "medium", "chaotic"],
        default="mild",
        help="Cut frequency: mild=1/beat, medium=1.5/beat, chaotic=2/beat (default: mild)",
    )
    parser.add_argument("--output", "-o", default=None, help="Output JSON file path")

    args = parser.parse_args()

    if not Path(args.audio).exists():
        print(f"Error: File not found: {args.audio}")
        sys.exit(1)

    result = extract_beats(
        audio_path=args.audio,
        fps=args.fps,
        duration=args.duration,
        intensity=args.intensity,
    )

    output_path = args.output or Path(args.audio).stem + "_beats.json"
    with open(output_path, "w") as f:
        json.dump(result, f, indent=2)

    print(f"\n✓ Detected tempo: {result['tempo_bpm']} BPM")
    print(f"✓ Total cut points: {result['total_beats']}")
    print(f"✓ Drop sections: {len(result['drops'])}")
    print(f"✓ Saved to: {output_path}")


if __name__ == "__main__":
    main()
