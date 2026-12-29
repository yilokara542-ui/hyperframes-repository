"use client";
import { ArrowRight, Split } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import type { TabProps } from "@/app/geschichte/[id]/[[...tab]]/page";
import { api, refresh, useApi, type StoryRow } from "@/lib/api";
import { GENRE, num } from "@/lib/labels";
import { useUi } from "./app";
import { StatusBadge, StoryCard } from "./story-bits";
import { Button, Card, CardTitle, Field, Select } from "./ui";

const TESTS: [string, string, string][] = [["hook", "Hooks", "Zwei andere erste Sätze, der Rest bleibt gleich"], ["anfang", "Anfang", "Ein anderer Einstieg in dieselbe Handlung"], ["untertitel", "Untertitel", "Andere Größe, Wortzahl und Position"], ["vorschaubild", "Vorschaubild", "Anderes Bild und anderer Text"], ["tempo", "Tempo", "Eine langsamere und eine schnellere Fassung"]];
export function VersionsTab({ s, job, start }: TabProps) {
  const router = useRouter(), { run } = useUi(), done = !!s.scenes.length;
  const [genre, setGenre] = useState(Object.keys(GENRE).find((g) => g !== s.genre)!);
  const { data: cmp } = useApi(`/stories/${s.id}/compare`), { data: all } = useApi<StoryRow[]>("/stories");
  const go = (path: string, json?: unknown) => run(async () => { const r = await api(path, { method: "POST", json }); refresh("/stories"); router.push(`/geschichte/${r.story_id}`); });
  const parts = s.series_id ? all?.filter((x) => x.series_id === s.series_id).sort((a, b) => a.part - b.part) : [];
  const variants = all?.filter((x) => (x.parent_id === s.id && x.relation !== "abtest" && x.relation !== "fortsetzung") || (x.id === s.parent_id && s.relation !== "fortsetzung" && s.relation !== "abtest"));
  return <div className="grid gap-6">
    {s.structure !== "einzel" && <Card><CardTitle side={<Button variant="primary" disabled={!!job || !s.script.beats} onClick={() => go(`/stories/${s.id}/continue`)}>Teil {s.part + 1} schreiben<ArrowRight /></Button>}>Teile dieser Serie</CardTitle>{s.script.open_question && <p className="mb-3">Offene Frage: <b>{s.script.open_question}</b></p>}{parts?.length ? <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">{parts.map((x) => <StoryCard key={x.id} s={x} />)}</div> : <p className="text-soft">Der nächste Teil knüpft an die offene Frage an und kennt alles, was bisher geschah.</p>}</Card>}
    <Card><CardTitle>A/B-Test</CardTitle><p className="mb-4 max-w-prose text-soft">Jeder Test ändert genau ein Merkmal. Nur so lässt sich ein Unterschied zuordnen. Bilder und Stimme werden wiederverwendet, wo es geht.</p>
      <div className="grid gap-2 sm:grid-cols-2 xl:grid-cols-3">{TESTS.map(([k, l, t]) => <button key={k} type="button" disabled={!!job || !done} onClick={() => start(`/stories/${s.id}/abtest`, { kind: k })} className="flex items-start gap-3 rounded-md border p-3 text-left hover:border-pine disabled:opacity-45"><Split className="mt-0.5 size-5 shrink-0" /><span><b className="block">{l}</b><span className="text-soft">{t}</span></span></button>)}</div>
      {cmp?.length > 1 && <div className="mt-5 overflow-x-auto"><table className="w-full min-w-[640px]"><thead><tr className="border-b text-left text-sm text-soft">{["Fassung", "Status", "Aufrufe", "Nach 3 s", "Bis zum Ende", "Geteilt"].map((h) => <th key={h} className="py-1.5 pr-3 font-medium">{h}</th>)}</tr></thead><tbody>{cmp.map((r: any) => <tr key={r.id} className="border-b"><td className="py-2 pr-3"><Link href={`/geschichte/${r.id}`} className="font-medium underline">{r.label}</Link></td><td className="pr-3"><StatusBadge status={r.status} /></td><td className="pr-3 tabular-nums">{num(r.stats?.views)}</td><td className="pr-3 tabular-nums">{r.stats?.retention_3s != null ? `${num(r.stats.retention_3s)} %` : "–"}</td><td className="pr-3 tabular-nums">{r.stats?.completion_rate != null ? `${num(r.stats.completion_rate)} %` : "–"}</td><td className="tabular-nums">{num(r.stats?.shares)}</td></tr>)}</tbody></table><p className="mt-2 text-sm text-soft">Die Zahlen trägst du unter <Link href="/analytics" className="underline">Analytics</Link> ein. Ein einzelner Test beweist wenig: Zufall und Uhrzeit wirken mit.</p></div>}</Card>
    <Card><CardTitle>Eigenständige Variante</CardTitle><p className="mb-4 max-w-prose text-soft">Dieselbe Ausgangslage in einem anderen Genre, mit neuer Handlung, neuem Twist und neuem Ende.</p><div className="flex flex-wrap items-end gap-3"><Field label="Genre" className="w-56"><Select options={Object.entries(GENRE).filter(([g]) => g !== s.genre)} value={genre} onChange={(e) => setGenre(e.target.value)} /></Field><Button variant="dark" disabled={!!job || !s.script.beats} onClick={() => go(`/stories/${s.id}/variant`, { genre })}>Variante schreiben</Button></div>{!!variants?.length && <div className="mt-5 grid gap-3 sm:grid-cols-2 xl:grid-cols-3">{variants.map((x) => <StoryCard key={x.id} s={x} />)}</div>}</Card>
  </div>;
}
