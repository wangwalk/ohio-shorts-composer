/**
 * Remotion Root — Register Ohio Shorts compositions
 *
 * Copy to src/Root.tsx in your Remotion project.
 * Adjust durationInFrames to match your BGM + target length.
 */

import { Composition } from "remotion";
import { OhioShort } from "./OhioShort";
import beatsData from "./beats.json";

export const RemotionRoot: React.FC = () => {
  const lastBeat = beatsData.beats[beatsData.beats.length - 1];
  const totalFrames = lastBeat
    ? lastBeat.frame + lastBeat.duration_frames + 5
    : 900; // fallback: 30s at 30fps

  return (
    <>
      <Composition
        id="OhioShort"
        component={OhioShort}
        durationInFrames={totalFrames}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          bgm: "bgm.mp3",
          grainOpacity: 0.2,
          desaturate: 20,
          textOverlay: "",
        }}
      />

      {/* Chaotic variant — tighter cuts */}
      <Composition
        id="OhioShortChaotic"
        component={OhioShort}
        durationInFrames={totalFrames}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          bgm: "bgm.mp3",
          grainOpacity: 0.35,
          desaturate: 30,
          textOverlay: "ONLY IN OHIO",
        }}
      />
    </>
  );
};
