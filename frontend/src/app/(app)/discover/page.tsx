import { DiscoveryFeed } from "@/features/discovery/discovery-feed";

export default async function DiscoverPage({ searchParams }: PageProps<"/discover">) {
  const { concept } = await searchParams;
  const selected = typeof concept === "string" ? concept : undefined;
  return <DiscoveryFeed key={selected ?? "all"} concept={selected} />;
}
