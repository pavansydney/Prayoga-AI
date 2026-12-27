import { AskStudio } from "@/features/studio/ask-studio";

export default async function AskPage({ searchParams }: { searchParams: Promise<{ concept?: string }> }) {
  const { concept } = await searchParams;
  const initial = typeof concept === "string" ? concept.replaceAll("-", " ").slice(0, 80) : "";
  return <AskStudio key={initial} initial={initial} />;
}
