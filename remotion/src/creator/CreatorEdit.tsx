import React from "react";
import {
  AbsoluteFill,
  CalculateMetadataFunction,
  Easing,
  OffthreadVideo,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Lifestyle & Creator Editorial mode (styles/lifestyle/).
// Draws, over an already-cut 9:16 video: phrase captions in one of five presets, punch-ins/pushes/snaps,
// and a small set of text overlays. Props come from tools/creator_captions.py, then Claude adds the
// zooms and overlays from the approved edit plan. Nothing here is decorative by default:
// with empty zooms/overlays you get the creator's footage plus clean captions.
// The video is muted here: the final audio mix is muxed back in with FFmpeg (see the render skill).

export type CaptionWord = { text: string; start: number; end: number; emph?: boolean };
export type CaptionPage = { words: CaptionWord[]; start: number; end: number };

export type CaptionPreset = {
  label: string;
  font: string;
  emphasis_font?: string;
  weight: number;
  size_px: number;
  case: "sentence" | "upper";
  color: string;
  shadow: string | null;
  box: { color: string; radius: number; padding_px: [number, number] } | null;
  max_words: number;
  max_chars_per_line: number;
  max_lines: number;
  y: number;
  animation: "cut" | "fade" | "pop";
  anim_frames: number;
  emphasis: "none" | "serif_italic_accent" | "bold_accent" | "scale_accent";
};

export type Zoom = {
  start: number;
  end: number;
  scale: number;
  focusX?: number; // 0-1, where the face is
  focusY?: number;
  easeFrames?: number;
  kind?: "punch" | "push" | "snap";
};

export type Overlay = {
  start: number;
  end: number;
  kind: "label" | "question" | "quote" | "aside" | "source" | "takeaway";
  text: string;
  x?: number; // 0-1 centre
  y?: number; // 0-1 centre
};

export type Brand = {
  accent: string;
  accent_on_dark: string;
  secondary: string;
  cream: string;
  ink: string;
  playful_accent: string;
  display_font: string;
  label_font: string;
};

export type Safe = { top: number; bottom: number; left: number; right: number };

export type CreatorEditProps = {
  video: string; // file name inside remotion/public/
  fps: number;
  durationInFrames: number;
  substyle?: string;
  captionPresetName?: string;
  captionPreset: CaptionPreset;
  captionY: number;
  showCaptions: boolean;
  brand: Brand;
  safe: Safe;
  pages: CaptionPage[];
  zooms: Zoom[];
  overlays: Overlay[];
};

const W = 1080;
const H = 1920;

export const calculateCreatorEditMetadata: CalculateMetadataFunction<CreatorEditProps> = ({ props }) => ({
  durationInFrames: Math.max(1, Math.round(props.durationInFrames)),
  fps: props.fps,
  width: W,
  height: H,
});

// ---------------------------------------------------------------- zooms

const zoomAt = (zooms: Zoom[], t: number, fps: number) => {
  const z = zooms.find((x) => t >= x.start && t < x.end);
  if (!z) return { scale: 1, ox: 0.5, oy: 0.4 };
  const kind = z.kind ?? "punch";
  const ease = kind === "snap" ? 0 : (z.easeFrames ?? 6) / fps;
  let scale = z.scale;
  if (kind === "push") {
    // slow push across the whole line (reflective emphasis)
    scale = interpolate(t, [z.start, z.end], [1, z.scale], {
      easing: Easing.inOut(Easing.ease),
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  } else if (ease > 0) {
    scale = interpolate(t, [z.start, z.start + ease], [1, z.scale], {
      easing: Easing.out(Easing.cubic),
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  }
  // return to wide happens on the cut at z.end (no zoom-out animation, which reads as "effect")
  return { scale, ox: z.focusX ?? 0.5, oy: z.focusY ?? 0.4 };
};

// ---------------------------------------------------------------- captions

const Caption: React.FC<{
  page: CaptionPage;
  preset: CaptionPreset;
  brand: Brand;
  y: number;
  safe: Safe;
  t: number;
  fps: number;
}> = ({ page, preset, brand, y, safe, t, fps }) => {
  const animS = preset.anim_frames / fps;
  let opacity = 1;
  let scale = 1;
  if (preset.animation === "fade" && animS > 0) {
    opacity = Math.min(
      interpolate(t, [page.start, page.start + animS], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
      interpolate(t, [page.end - animS, page.end], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
    );
  } else if (preset.animation === "pop" && animS > 0) {
    scale = interpolate(t, [page.start, page.start + animS], [0.92, 1], {
      easing: Easing.out(Easing.back(1.6)),
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  }

  const accent = preset.box ? brand.accent : preset.emphasis === "scale_accent" ? brand.playful_accent : brand.accent_on_dark;
  const text = (s: string) => (preset.case === "upper" ? s.toUpperCase() : s);

  const inner = (
    <span>
      {page.words.map((w, i) => {
        const emph = w.emph && preset.emphasis !== "none";
        const style: React.CSSProperties = {};
        if (emph && preset.emphasis === "serif_italic_accent") {
          Object.assign(style, { fontFamily: preset.emphasis_font ?? brand.display_font, fontStyle: "italic", fontWeight: 400, color: accent });
        } else if (emph && preset.emphasis === "bold_accent") {
          Object.assign(style, { fontWeight: 800, color: accent });
        } else if (emph && preset.emphasis === "scale_accent") {
          Object.assign(style, { color: accent, fontSize: "1.15em" });
        }
        return (
          <span key={i} style={style}>
            {text(w.text)}
            {i < page.words.length - 1 ? " " : ""}
          </span>
        );
      })}
    </span>
  );

  const maxWidth = W - Math.max(safe.left, 60) - Math.max(safe.right, 60);
  return (
    <div
      style={{
        position: "absolute",
        left: Math.max(safe.left, 60),
        width: maxWidth,
        top: y * H,
        transform: `translateY(-50%) scale(${scale})`,
        display: "flex",
        justifyContent: "center",
        opacity,
      }}
    >
      <div
        style={{
          fontFamily: preset.font,
          fontWeight: preset.weight,
          fontSize: preset.size_px,
          lineHeight: 1.22,
          color: preset.color,
          textAlign: "center",
          textShadow: preset.shadow ?? undefined,
          maxWidth: preset.max_chars_per_line * preset.size_px * 0.56,
          backgroundColor: preset.box?.color,
          borderRadius: preset.box?.radius,
          padding: preset.box ? `${preset.box.padding_px[0]}px ${preset.box.padding_px[1]}px` : undefined,
          boxDecorationBreak: "clone",
          WebkitBoxDecorationBreak: "clone",
        }}
      >
        {inner}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- overlays

const OverlayView: React.FC<{ o: Overlay; brand: Brand; safe: Safe; t: number; fps: number }> = ({ o, brand, safe, t, fps }) => {
  const f = 4 / fps;
  const opacity = Math.min(
    interpolate(t, [o.start, o.start + f], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
    interpolate(t, [o.end - f, o.end], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
  );
  const defaults: Record<Overlay["kind"], number> = {
    label: 0.17,
    question: 0.22,
    quote: 0.28,
    aside: 0.3,
    source: 0.45,
    takeaway: 0.25,
  };
  const yPx = Math.max(safe.top + 20, (o.y ?? defaults[o.kind]) * H);
  const left = Math.max(safe.left, 60);
  const width = W - left - Math.max(safe.right, 60);
  const base: React.CSSProperties = { position: "absolute", left, width, top: yPx, transform: "translateY(-50%)", display: "flex", justifyContent: "center", opacity };
  const shadow = "0 2px 12px rgba(0,0,0,0.55)";

  let box: React.ReactNode;
  switch (o.kind) {
    case "label":
      box = (
        <div style={{ fontFamily: brand.label_font, fontSize: 30, letterSpacing: "0.15em", color: "#FFFFFF", textShadow: shadow, textTransform: "uppercase" }}>
          {o.text}
        </div>
      );
      break;
    case "question":
      box = (
        <div style={{ fontFamily: brand.display_font, fontSize: 72, lineHeight: 1.05, color: "#FFFFFF", textAlign: "center", textShadow: shadow }}>
          {o.text}
        </div>
      );
      break;
    case "quote":
      box = (
        <div style={{ fontFamily: brand.display_font, fontStyle: "italic", fontSize: 58, lineHeight: 1.15, color: brand.cream, textAlign: "center", textShadow: shadow }}>
          “{o.text}”
        </div>
      );
      break;
    case "aside":
      box = (
        <div style={{ fontFamily: "Inter, 'Segoe UI', Arial, sans-serif", fontWeight: 700, fontSize: 38, color: brand.ink, backgroundColor: brand.playful_accent, padding: "6px 16px", borderRadius: 8, transform: "rotate(-3deg)" }}>
          {o.text}
        </div>
      );
      break;
    case "source":
      box = (
        <div style={{ fontFamily: brand.label_font, fontSize: 24, letterSpacing: "0.12em", color: brand.cream, textShadow: shadow, textTransform: "uppercase" }}>
          {o.text}
        </div>
      );
      break;
    case "takeaway":
      box = (
        <div style={{ fontFamily: "Inter, 'Segoe UI', Arial, sans-serif", fontWeight: 700, fontSize: 46, lineHeight: 1.2, color: brand.ink, backgroundColor: brand.cream, padding: "18px 26px", borderRadius: 10, textAlign: "center", borderLeft: `8px solid ${brand.accent}` }}>
          {o.text}
        </div>
      );
      break;
  }
  return (
    <div style={{ ...base, left: o.x !== undefined ? o.x * W - width / 2 : base.left }}>
      {box}
    </div>
  );
};

// ---------------------------------------------------------------- composition

export const CreatorEdit: React.FC<CreatorEditProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const { scale, ox, oy } = zoomAt(props.zooms, t, fps);
  const page = props.showCaptions ? props.pages.find((p) => t >= p.start && t < p.end) : undefined;
  const overlays = props.overlays.filter((o) => t >= o.start && t < o.end);

  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <AbsoluteFill style={{ transform: `scale(${scale})`, transformOrigin: `${ox * 100}% ${oy * 100}%` }}>
        <OffthreadVideo src={staticFile(props.video)} muted style={{ width: W, height: H, objectFit: "cover" }} />
      </AbsoluteFill>
      {overlays.map((o, i) => (
        <OverlayView key={i} o={o} brand={props.brand} safe={props.safe} t={t} fps={fps} />
      ))}
      {page ? (
        <Caption page={page} preset={props.captionPreset} brand={props.brand} y={props.captionY} safe={props.safe} t={t} fps={fps} />
      ) : null}
    </AbsoluteFill>
  );
};
