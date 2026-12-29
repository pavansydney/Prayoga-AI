import { AskStudio } from "@/features/studio/ask-studio";

export default async function AskPage({ searchParams }: { searchParams: Promise<{ concept?: string; start?: string }> }) {
  const { concept, start } = await searchParams;
  const auto = typeof start === "string" ? start.slice(0, 200) : "";
  const initial = typeof concept === "string" ? concept.replaceAll("-", " ").slice(0, 80) : auto;
  return <AskStudio key={initial} initial={initial} autoStart={Boolean(auto)} />;
}
