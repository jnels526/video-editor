import React from "react";
import {
  AbsoluteFill,
  CalculateMetadataFunction,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Word-by-word captions over an already-cut 9:16 talking-head video.
// Look follows styles/history.md: heavy sans, ALL CAPS, 1-3 words, white with soft shadow,
// indigo rounded box behind the spoken word, optional white headline box at the top.

export type CaptionWord = { text: string; start: number; end: number };
export type CaptionPage = { words: CaptionWord[]; start: number; end: number };

export type TalkingHeadCaptionsProps = {
  video: string; // file name inside the public dir
  durationInFrames: number;
  fps: number;
  pages: CaptionPage[];
  headline: string[]; // empty array = no headline
  captionCenterY: number; // px from top (1920 tall)
  highlight: string;
};

export const calculateTalkingHeadMetadata: CalculateMetadataFunction<
  TalkingHeadCaptionsProps
> = ({ props }) => ({
  durationInFrames: props.durationInFrames,
  fps: props.fps,
  width: 1080,
  height: 1920,
});

const FONT = "'Montserrat', 'Arial Black', 'Arial', sans-serif";
const MAX_WIDTH = 780; // keeps the right edge clear of the app buttons (right 150px)
const BASE_SIZE = 90; // ~65px cap height

const Caption: React.FC<{ page: CaptionPage; t: number; y: number; highlight: string }> = ({
  page,
  t,
  y,
  highlight,
}) => {
  const chars = page.words.map((w) => w.text).join(" ").length;
  const size = Math.min(BASE_SIZE, MAX_WIDTH / (chars * 0.8 + 0.6));
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top: y - size * 0.75,
        display: "flex",
        justifyContent: "center",
      }}
    >
      <div style={{ display: "flex", gap: size * 0.22, maxWidth: MAX_WIDTH, flexWrap: "nowrap" }}>
        {page.words.map((w, i) => {
          const active = t >= w.start && t < w.end + 0.001;
          return (
            <span
              key={i}
              style={{
                fontFamily: FONT,
                fontWeight: 900,
                fontSize: size,
                lineHeight: 1.15,
                color: "white",
                textTransform: "uppercase",
                padding: `${size * 0.04}px ${size * 0.16}px`,
                borderRadius: size * 0.2,
                backgroundColor: active ? highlight : "transparent",
                textShadow: active ? "none" : "0 4px 14px rgba(0,0,0,0.55), 0 2px 3px rgba(0,0,0,0.5)",
                boxShadow: active ? "0 6px 18px rgba(0,0,0,0.35)" : "none",
                whiteSpace: "nowrap",
              }}
            >
              {w.text}
            </span>
          );
        })}
      </div>
    </div>
  );
};

export const TalkingHeadCaptions: React.FC<TalkingHeadCaptionsProps> = ({
  video,
  pages,
  headline,
  captionCenterY,
  highlight,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const page = pages.find((p) => t >= p.start && t < p.end);
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <OffthreadVideo src={staticFile(video)} muted />
      {headline.length > 0 ? (
        <div
          style={{
            position: "absolute",
            top: 252, // just below the app's top bar (top 250px)
            left: 60,
            right: 150, // clear of the app buttons on the right
            display: "flex",
            justifyContent: "center",
          }}
        >
          <div
            style={{
              backgroundColor: "white",
              color: "black",
              fontFamily: FONT,
              fontWeight: 900,
              fontSize: 40,
              lineHeight: 1.18,
              whiteSpace: "nowrap",
              textAlign: "center",
              textTransform: "uppercase",
              padding: "14px 26px",
              borderRadius: 6,
              boxShadow: "0 6px 20px rgba(0,0,0,0.3)",
            }}
          >
            {headline.map((l, i) => (
              <div key={i}>{l}</div>
            ))}
          </div>
        </div>
      ) : null}
      {page ? <Caption page={page} t={t} y={captionCenterY} highlight={highlight} /> : null}
    </AbsoluteFill>
  );
};
