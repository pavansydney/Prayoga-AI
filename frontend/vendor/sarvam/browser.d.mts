export type VoiceState = "idle" | "connecting" | "connected" | "speaking" | "listening" | "error";
export class BrowserAudioInterface { constructor(rate: number); }
export class ConversationAgent {
  constructor(options: {
    apiKey: "";
    config: {
      agent_variables?: Record<string, string>;
      initial_bot_message?: string;
      initial_language_name?: string;
      sign: () => Promise<{url: string; reference_id: string}>;
      user_identifier_type: "custom"; user_identifier: string;
      interaction_type: "call"; input_sample_rate: number; output_sample_rate: number;
    };
    audioInterface: BrowserAudioInterface;
    stateCallback: (state: VoiceState) => void;
    transcriptCallback: (msg: {role: "user" | "bot"; content: string}) => Promise<void>;
    endCallback: () => Promise<void>;
  });
  start(): Promise<void>;
  stop(): Promise<void>;
  mute(): void;
  unmute(): void;
  waitForConnect(seconds: number): Promise<boolean>;
  waitForDisconnect(): Promise<void>;
}
