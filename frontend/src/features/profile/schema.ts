import { z } from "zod";

export const INTERESTS = [
  "cricket", "science", "space", "cooking", "automobiles", "technology",
  "nature", "shopping", "sports", "art", "mathematics",
] as const;

export const GOALS = ["school-subjects", "practical-thinking", "everyday-science", "problem-solving"] as const;
export const GRADES = [5, 6, 7, 8, 9, 10] as const;

export const profileSchema = z.object({
  language: z.enum(["en-IN", "te-IN", "hi-IN"]),
  nickname: z
    .string()
    .trim()
    .min(1, "validation.nickname")
    .max(30, "validation.nickname")
    .regex(/^[^<>@]*$/, "validation.nickname"),
  grade: z.number().int().min(5).max(10),
  interests: z.array(z.string()).min(1, "validation.interests"),
  goals: z.array(z.string()),
});

export type ProfileForm = z.infer<typeof profileSchema>;
