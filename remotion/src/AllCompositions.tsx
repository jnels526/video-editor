import { Composition } from "remotion";
import { RemotionRoot } from "./Root";
import {
  CreatorEdit,
  CreatorEditProps,
  calculateCreatorEditMetadata,
} from "./creator/CreatorEdit";
import presets from "../../styles/lifestyle/presets.json";

// Everything Remotion can render. Root.tsx holds the original compositions (history captions, setup test);
// the Lifestyle & Creator mode's composition is added here so Root.tsx stays untouched.
const defaultCreatorProps: CreatorEditProps = {
  video: "assembled.mp4",
  fps: 30,
  durationInFrames: 90,
  captionPresetName: "conversational",
  captionPreset: presets.caption_presets.conversational as CreatorEditProps["captionPreset"],
  captionY: presets.caption_presets.conversational.y,
  showCaptions: true,
  brand: presets.brand,
  safe: presets.platforms.all.safe,
  pages: [],
  zooms: [],
  overlays: [],
};

export const AllCompositions: React.FC = () => {
  return (
    <>
      <RemotionRoot />
      <Composition
        id="CreatorEdit"
        component={CreatorEdit}
        calculateMetadata={calculateCreatorEditMetadata}
        durationInFrames={90}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={defaultCreatorProps}
      />
    </>
  );
};
