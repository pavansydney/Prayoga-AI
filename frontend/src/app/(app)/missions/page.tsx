import { RecentLessons, ResumeLesson } from "@/features/studio/recent-lessons";
import { SkillPassport } from "@/features/studio/skill-passport";

export default async function MissionsPage({searchParams}: PageProps<"/missions">) {
  const {lesson} = await searchParams;
  if (typeof lesson === "string" && lesson) return <ResumeLesson key={lesson} id={lesson} />;
  return <div className="space-y-5"><RecentLessons /><SkillPassport /></div>;
}
