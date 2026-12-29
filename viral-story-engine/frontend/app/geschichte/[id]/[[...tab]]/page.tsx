"use client";
import { Copy, Download, Trash2 } from "lucide-react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect } from "react";
import { useUi } from "@/components/app";
import { JobBar, ScoreBadge, StatusBadge } from "@/components/story-bits";
import { ScenesTab } from "@/components/tab-scenes";
import { ScriptTab } from "@/components/tab-script";
import { VersionsTab } from "@/components/tab-versions";
import { VideoTab } from "@/components/tab-video";
import { VoiceTab } from "@/components/tab-voice";
import { Badge, Button, buttonClass, cn, Empty, Spinner } from "@/components/ui";
import { api, refresh, useApi, type Job, type Story } from "@/lib/api";
import { GENRE, RELATION, sec, STRUCTURE } from "@/lib/labels";

const TABS = [["", "Skript"], ["szenen", "Szenen"], ["stimme", "Stimme und Ton"], ["video", "Video"], ["versionen", "Versionen"]];
export default function Page() {
  const { id, tab } = useParams<{ id: string; tab?: string[] }>(), at = tab?.[0] ?? "";
  const router = useRouter(), { run, ask, say } = useUi();
  const { data: s, error, mutate } = useApi<Story>(`/stories/${id}`);
  const { data: jobs, mutate: reload } = useApi<Job[]>(`/jobs?story_id=${id}`, 1500);
  const job = jobs?.find((j) => j.status === "wartet" || j.status === "läuft"), last = jobs?.[0];
  useEffect(() => { try { localStorage.setItem("vse-story", id); } catch {} }, [id]);
  useEffect(() => { if (last && !["wartet", "läuft"].includes(last.status)) { mutate(); refresh(`/stories/${id}/c`); } }, [last?.id, last?.status, id, mutate]); // eslint-disable-line
  if (error) return <Empty title={error.message}>{error.hint || <Link href="/bibliothek" className="underline">Zur Bibliothek</Link>}</Empty>;
  if (!s) return <Spinner />;
  const start = (path: string, json?: unknown) => run(async (accept) => { const q = accept != null ? `${path.includes("?") ? "&" : "?"}accept_cost=${accept}` : ""; const r = await api(path + q, { method: "POST", json }); reload(); return r; });
  const save = (path: string, json: unknown) => run(async () => { const r = await api<Story>(path, { method: "PATCH", json }); mutate(r, false); refresh(`/stories/${id}/c`); return r; });
  const p = { s, job, start, save, mutate, reload };
  return <>
    <header className="mb-5"><div className="flex flex-wrap items-start justify-between gap-3"><div className="min-w-0"><h1 className="text-3xl leading-tight font-semibold">{s.title}</h1><p className="mt-1 text-soft">{GENRE[s.genre]}, {STRUCTURE[s.structure]}{s.structure !== "einzel" && `, Teil ${s.part}`}, {sec(s.duration_s ?? s.length_s)}</p></div>
      <div className="flex flex-wrap gap-2"><a className={buttonClass({ size: "sm" })} href={`/api/stories/${id}/export?what=text`}><Download />Text</a><Button size="sm" onClick={() => run(async () => { const n = await api(`/stories/${id}/duplicate`, { method: "POST" }); refresh("/stories"); say("Kopie angelegt"); router.push(`/geschichte/${n.id}`); })}><Copy />Duplizieren</Button><Button size="sm" variant="danger" onClick={async () => { if (await ask("Geschichte löschen?", `„${s.title}“ wird mit Bildern, Stimme und Video endgültig gelöscht.`, "Löschen")) run(async () => { await api(`/stories/${id}`, { method: "DELETE" }); refresh("/stories"); router.push("/bibliothek"); }); }}><Trash2 />Löschen</Button></div></div>
      <div className="mt-2 flex flex-wrap gap-1.5"><StatusBadge status={s.status} /><ScoreBadge score={s.score} />{s.relation && <Badge>{RELATION[s.relation]}{s.variant_label && `: ${s.variant_label}`}</Badge>}</div></header>
    <nav className="mb-5 flex gap-1 overflow-x-auto border-b" aria-label="Bereiche der Geschichte">{TABS.map(([k, l]) => <Link key={k} href={`/geschichte/${id}${k && `/${k}`}`} aria-current={at === k ? "page" : undefined} className={cn("-mb-px shrink-0 border-b-2 px-4 py-2.5", at === k ? "border-signal font-semibold" : "border-transparent text-soft hover:text-ink")}>{l}</Link>)}</nav>
    {job && <JobBar job={job} className="mb-5" />}
    {!job && last?.status === "fehler" && Date.now() - Date.parse((last as any).updated_at) < 3600e3 && <div className="mb-5 rounded-lg bg-[#fbe3e0] p-4 text-bad"><p className="font-semibold">{last.error}</p><p>{last.hint}</p></div>}
    {at === "szenen" ? <ScenesTab {...p} /> : at === "stimme" ? <VoiceTab {...p} /> : at === "video" ? <VideoTab {...p} /> : at === "versionen" ? <VersionsTab {...p} /> : <ScriptTab {...p} />}
  </>;
}
export type TabProps = { s: Story; job?: Job; start: (path: string, json?: unknown) => Promise<any>; save: (path: string, json: unknown) => Promise<Story | undefined>; mutate: any; reload: () => void };
