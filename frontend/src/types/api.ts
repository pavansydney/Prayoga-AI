export type Language = "en-IN" | "te-IN" | "hi-IN";
export type ContextType = "academic" | "familiar" | "unfamiliar";
export type AnswerType = "mcq" | "numeric" | "slider" | "prediction";
export type ReasonCode = "interest" | "practice_gap" | "new_context" | "revision" | "misconception" | "explore";
export type Source = "feed" | "diagnostic" | "scan" | "challenge";

export interface Named {
  id: string;
  name: string;
}

export interface Option {
  id: string;
  text: string;
}

export interface Profile {
  id: string;
  nickname: string;
  language: Language;
  grade: number;
  interests: string[];
  goals: string[];
  is_demo: boolean;
}

export type ProfileInput = Omit<Profile, "id" | "is_demo">;

export interface Session {
  token: string;
  profile: Profile;
}

export interface Challenge {
  id: string;
  concept: Named;
  subject: Named;
  context_type: ContextType;
  answer_type: AnswerType;
  difficulty: number;
  estimated_minutes: number;
  /** Language of this card's text, which can lag the UI language while it reloads. */
  language: Language;
  title: string;
  context: string;
  question: string;
  options: Option[];
  unit: string | null;
  unit_choices: string[];
  slider: { min: number; max: number; step: number; start: number } | null;
  learning_objective: string;
  real_world_application: string;
  related: Named[];
  hint_count: number;
  hints: string[];
  status: "new" | "in_progress" | "solved" | "revealed";
  saved: boolean;
  reasons: ReasonCode[];
}

export interface Feed {
  items: Challenge[];
  session_length: number;
}

export interface Reasoning {
  question: string;
  options: Option[];
}

export interface AttemptResult {
  correct: boolean;
  feedback: string | null;
  hints: string[];
  explanation: string | null;
  reasoning: Reasoning | null;
  next_challenge_id: string | null;
}

export interface HintResult {
  hints: string[];
  hint_count: number;
}

export interface RevealResult {
  answer: string;
  explanation: string;
  next_challenge_id: string | null;
}

export interface ReasoningResult {
  correct: boolean;
  explanation: string;
  next_challenge_id: string | null;
}

export interface DemoObject {
  id: string;
  name: string;
  notice: string;
  concepts: Named[];
  challenge_id: string;
}

export interface MissionField {
  id: string;
  kind: "number" | "text" | "choice";
  label: string;
  options: Option[];
}

export type MissionStatus = "new" | "verified" | "needs_review" | "self_review";

export interface Mission {
  id: string;
  concept: Named;
  difficulty: number;
  estimated_minutes: number;
  title: string;
  objective: string;
  materials: string[];
  instructions: string[];
  safety: string;
  observations: string;
  submission: string;
  criteria: string[];
  fields: MissionField[];
  status: MissionStatus;
}

export interface MissionResult {
  status: Exclude<MissionStatus, "new">;
  detail: string;
}

export interface Mastery {
  concept: Named;
  subject: Named;
  academic_accuracy: number | null;
  familiar_accuracy: number | null;
  unfamiliar_accuracy: number | null;
  practical_accuracy: number | null;
  reasoning_quality: number | null;
  knowledge_gap: number | null;
  transfer_score: number | null;
  evidence_count: number;
  successful_attempts: number;
  failed_attempts: number;
  hint_dependency: number | null;
  misconceptions: { code: string; count: number; feedback: string }[];
  status: "no_evidence" | "insufficient" | "early_indicator";
  missing: ("practical" | "unfamiliar" | "reasoning" | "more_attempts")[];
}

export interface Growth {
  sample: boolean;
  overall: {
    academic_accuracy: number | null;
    practical_accuracy: number | null;
    knowledge_gap: number | null;
    transfer_score: number | null;
    scored_concepts: number;
    evidence_count: number;
  };
  concepts_explored: number;
  missions_completed: number;
  subjects: Named[];
  concepts: Mastery[];
  weekly: { day: string; attempts: number; correct: number }[];
  strengths: Named[];
  improvements: Named[];
  recommended: Challenge[];
  recommended_missions: Named[];
}
