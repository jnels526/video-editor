import { Composition } from "remotion";
import { MyComposition } from "./Composition";
import { SetupTest } from "./SetupTest";
import {
  TalkingHeadCaptions,
  calculateTalkingHeadMetadata,
} from "./TalkingHeadCaptions";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <MyComposition />
      <Composition
        id="TalkingHeadCaptions"
        component={TalkingHeadCaptions}
        calculateMetadata={calculateTalkingHeadMetadata}
        durationInFrames={90}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          video: "assembled.mp4",
          durationInFrames: 90,
          fps: 30,
          pages: [],
          headline: [],
          captionCenterY: 1250,
          highlight: "#5B5BE6",
        }}
      />
      <Composition
        id="SetupTest"
        component={SetupTest}
        durationInFrames={90}
        fps={30}
        width={1080}
        height={1920}
      />
    </>
  );
};
