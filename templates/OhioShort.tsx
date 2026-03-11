/**
 * Ohio Shorts Composer — Remotion Composition
 *
 * Drop this into your Remotion project's src/ directory.
 * Requires beats.json (from fetch_beats.py) and clips.json in the same folder.
 *
 * clips.json format:
 * [
 *   { "file": "clips/cat_cereal.mp4", "startFrom": 0 },
 *   { "file": "clips/dog_mirror.mp4", "startFrom": 2 },
 *   ...
 * ]
 */

import {
  AbsoluteFill,
  Audio,
  Sequence,
  Video,
  staticFile,
  useVideoConfig,
} from "remotion";
import beatsData from "./beats.json";
import clipsData from "./clips.json";

interface Beat {
  index: number;
  time_seconds: number;
  frame: number;
  duration_seconds: number;
  duration_frames: number;
}

interface Clip {
  file: string;
  startFrom?: number;
}

interface OhioShortProps {
  bgm: string;
  grainOpacity?: number;
  desaturate?: number;
  textOverlay?: string;
}

// Grain overlay using SVG turbulence filter
const GrainOverlay: React.FC<{ opacity: number }> = ({ opacity }) => (
  <AbsoluteFill style={{ pointerEvents: "none", zIndex: 10 }}>
    <svg width="100%" height="100%" style={{ opacity }}>
      <filter id="grain">
        <feTurbulence
          type="fractalNoise"
          baseFrequency="0.65"
          numOctaves="3"
          stitchTiles="stitch"
        />
        <feColorMatrix type="saturate" values="0" />
        <feBlend in="SourceGraphic" mode="multiply" />
      </filter>
      <rect width="100%" height="100%" filter="url(#grain)" />
    </svg>
  </AbsoluteFill>
);

// Vignette overlay
const Vignette: React.FC = () => (
  <AbsoluteFill
    style={{
      pointerEvents: "none",
      zIndex: 9,
      background:
        "radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,0.6) 100%)",
    }}
  />
);

export const OhioShort: React.FC<OhioShortProps> = ({
  bgm = "bgm.mp3",
  grainOpacity = 0.2,
  desaturate = 20,
  textOverlay,
}) => {
  const { fps } = useVideoConfig();
  const beats: Beat[] = beatsData.beats;
  const clips: Clip[] = clipsData;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#000",
        filter: `saturate(${100 - desaturate}%)`,
      }}
    >
      {/* BGM */}
      <Audio src={staticFile(bgm)} />

      {/* Beat-synced clip sequences */}
      {beats.map((beat, i) => {
        const clip = clips[i % clips.length];
        const durationFrames = Math.max(beat.duration_frames, 1);

        return (
          <Sequence
            key={beat.index}
            from={beat.frame}
            durationInFrames={durationFrames}
          >
            <AbsoluteFill>
              <Video
                src={staticFile(clip.file)}
                startFrom={(clip.startFrom ?? 0) * fps}
                style={{
                  width: "100%",
                  height: "100%",
                  objectFit: "cover",
                }}
              />
            </AbsoluteFill>
          </Sequence>
        );
      })}

      {/* Vignette */}
      <Vignette />

      {/* Film grain */}
      <GrainOverlay opacity={grainOpacity} />

      {/* Optional text overlay */}
      {textOverlay && (
        <AbsoluteFill
          style={{
            zIndex: 20,
            display: "flex",
            alignItems: "flex-end",
            justifyContent: "center",
            paddingBottom: "12%",
            pointerEvents: "none",
          }}
        >
          <span
            style={{
              fontFamily: "Impact, Arial Black, sans-serif",
              fontSize: 72,
              color: "#fff",
              textShadow:
                "-3px -3px 0 #000, 3px -3px 0 #000, -3px 3px 0 #000, 3px 3px 0 #000",
              textAlign: "center",
              maxWidth: "90%",
              lineHeight: 1.1,
              textTransform: "uppercase",
            }}
          >
            {textOverlay}
          </span>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
