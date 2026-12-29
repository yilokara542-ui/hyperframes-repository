"use client";
import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { StoryCard } from "./story-bits";
import { Empty, Head, Spinner } from "./ui";
import { useApi, type StoryRow } from "@/lib/api";

/** Menüpunkte für Szenen, Video und Stimme öffnen die zuletzt bearbeitete Geschichte oder lassen eine wählen. */
export function Picker({ tab, title, text }: { tab: string; title: string; text: string }) {
  const router = useRouter();
  const { data } = useApi<StoryRow[]>("/stories");
  useEffect(() => { let last: string | null = null; try { last = localStorage.getItem("vse-story"); } catch {} if (data?.some((s) => s.id === last)) router.replace(`/geschichte/${last}/${tab}`); }, [data, router, tab]);
  return <><Head title={title} text={text} />{!data ? <Spinner /> : data.length ? <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3" onClickCapture={(e) => { const a = (e.target as HTMLElement).closest("a"); if (a) { e.preventDefault(); router.push(`${a.getAttribute("href")}/${tab}`); } }}>{data.map((s) => <StoryCard key={s.id} s={s} />)}</div> : <Empty title="Noch keine Geschichte">Erstelle zuerst eine neue Story.</Empty>}</>;
}
