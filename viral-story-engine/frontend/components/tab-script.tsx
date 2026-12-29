"use client";
import { ArrowRight, Pencil, RefreshCw, Sparkles } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import type { TabProps } from "@/app/geschichte/[id]/[[...tab]]/page";
import { useApi, type Beat, type Character } from "@/lib/api";
import { SCORE, SECTION } from "@/lib/labels";
import { useUi } from "./app";
import { Thumb } from "./story-bits";
import { Badge, Button, buttonClass, Card, CardTitle, Empty, Field, Input, Notice, Select, Textarea } from "./ui";

export function ScriptTab({ s, job, start, save }: TabProps) {
  const { ask } = useUi(), url = `/stories/${s.id}`, beats = s.script.beats, d = s.score_detail;
  const [edit, setEdit] = useState<Beat[] | null>(null);
  const [note, setNote] = useState("");
  const { data: chars } = useApi<Character[]>("/characters");
  const cast = new Set(s.scenes.flatMap((x) => x.character_ids));
  if (!beats?.length) return job ? <p className="text-soft">Deine Geschichte entsteht gerade.</p> : <Empty title="Noch kein Skript"><p className="mb-4">Die Geschichte wird geschrieben, bewertet und in Szenen zerlegt.</p><Button variant="primary" onClick={() => start(`${url}/write?split=true`)}><Sparkles />Skript schreiben</Button></Empty>;
  const store = async () => {
    if (s.scenes.length && !(await ask("Skript ändern?", "Die Szenen werden danach neu aufgeteilt. Bereits erzeugte Bilder mit gleichem Inhalt werden wiederverwendet.", "Skript speichern"))) return;
    if (await save(url, { beats: edit })) setEdit(null);
  };
  const improve = (focus: string) => start(`${url}/improve`, { focus, note });
  return <div className="grid items-start gap-6 xl:grid-cols-[minmax(0,1fr)_22rem]">
    <div className="grid min-w-0 gap-6">
      <Card className="p-5 sm:p-7"><CardTitle side={edit ? <div className="flex gap-2"><Button size="sm" onClick={() => setEdit(null)}>Verwerfen</Button><Button size="sm" variant="primary" onClick={store}>Speichern</Button></div> : <Button size="sm" disabled={!!job} onClick={() => setEdit(beats.map((b) => ({ ...b })))}><Pencil />Bearbeiten</Button>}>Skript</CardTitle>
        <div className="grid gap-4">{(edit ?? beats).map((b, i) => <div key={i} className="grid gap-1 sm:grid-cols-[7.5rem_minmax(0,1fr)] sm:gap-4">{edit ? <Select aria-label="Abschnitt" options={SECTION} value={b.section} onChange={(e) => setEdit(edit.map((x, k) => (k === i ? { ...x, section: e.target.value } : x)))} /> : <p className="pt-0.5 text-sm text-soft">{i && beats[i - 1].section === b.section ? "" : SECTION[b.section]}</p>}
          {edit ? <Textarea aria-label="Text" value={b.text} onChange={(e) => setEdit(edit.map((x, k) => (k === i ? { ...x, text: e.target.value } : x)))} /> : <p className={b.section === "hook" ? "text-2xl leading-snug font-semibold" : "max-w-[62ch] text-lg leading-relaxed"}>{b.text}</p>}</div>)}</div>
        {edit && <Button className="mt-4" size="sm" onClick={() => setEdit([...edit, { section: "escalation", text: "" }])}>Abschnitt anfügen</Button>}</Card>
      <div className="flex flex-wrap gap-2">{s.scenes.length ? <Link href={`/geschichte/${s.id}/szenen`} className={buttonClass({ variant: "primary" })}>Weiter zu den Szenen<ArrowRight /></Link> : <Button variant="primary" disabled={!!job || !!edit} onClick={() => start(`${url}/split`)}>In Szenen aufteilen<ArrowRight /></Button>}<Button disabled={!!job} onClick={async () => { if (await ask("Neu schreiben?", "Das jetzige Skript und die Szenen werden ersetzt.", "Neu schreiben")) start(`${url}/write?split=true`); }}><RefreshCw />Komplett neu schreiben</Button></div>
      <Card><CardTitle>Beschreibung für TikTok</CardTitle><Textarea key={s.description} defaultValue={s.description} aria-label="Beschreibung" onBlur={(e) => e.target.value !== s.description && save(url, { description: e.target.value })} /></Card>
    </div>
    <div className="grid min-w-0 gap-6">
      <Card><CardTitle side={d.stale && <Badge tone="warn">Text seitdem geändert</Badge>}>Bewertung</CardTitle>
        <p className="mb-3"><span className="text-4xl font-semibold tabular-nums">{d.total ?? "–"}</span> <span className="text-soft">von 100, Ziel ab 75</span></p>
        <ul className="grid gap-2">{Object.entries(SCORE).map(([k, l]) => <li key={k} className="grid grid-cols-[7.5rem_minmax(0,1fr)_1.5rem] items-center gap-2"><span>{l}</span><span className="h-2 rounded-full bg-desk"><span className={`block h-full rounded-full ${(d.scores?.[k] ?? 0) >= 7 ? "bg-pine" : "bg-signal"}`} style={{ width: `${(d.scores?.[k] ?? 0) * 10}%` }} /></span><span className="text-right tabular-nums">{d.scores?.[k] ?? "–"}</span></li>)}</ul>
        {(d.history?.length ?? 0) > 1 && <p className="mt-3 text-sm text-soft">Automatisch überarbeitet: {d.history!.join(" → ")} Punkte</p>}
        {!!d.issues?.length && <Notice className="mt-3"><ul className="grid gap-1">{d.issues.map((x) => <li key={x}>{x}</li>)}</ul></Notice>}
        {!!d.problems?.filter((x) => !d.issues?.includes(x)).length && <details className="mt-3" open><summary className="font-medium">Schwächen laut Lektorat</summary><ul className="mt-1 list-disc pl-5">{d.problems.filter((x) => !d.issues?.includes(x)).map((x) => <li key={x}>{x}</li>)}</ul></details>}
        <p className="mt-3 text-sm text-soft">{d.judge === "mock" ? "Regelbasierte Demo-Bewertung. " : ""}Die Punkte messen das Handwerk der Geschichte und sagen keine Reichweite voraus.</p></Card>
      <Card><CardTitle>Verbessern</CardTitle><Field label="Dein Wunsch (freiwillig)"><Input value={note} maxLength={800} onChange={(e) => setNote(e.target.value)} placeholder="Der Schaffner soll freundlicher wirken" /></Field>
        <div className="mt-3 grid grid-cols-2 gap-2">{[["hook", "Hook"], ["spannung", "Spannung"], ["twist", "Twist"], ["ende", "Ende"]].map(([k, l]) => <Button key={k} disabled={!!job} onClick={() => improve(k)}>{l}</Button>)}<Button className="col-span-2" variant="dark" disabled={!!job} onClick={() => improve("gesamt")}><Sparkles />Ganzes Skript verbessern</Button></div></Card>
      <Card><CardTitle side={s.originality.compared != null && <Badge tone={s.originality.ok ? "good" : "warn"}>{s.originality.ok ? "Eigenständig" : "Prüfen"}</Badge>}>Originalität</CardTitle>{s.originality.warnings?.map((w) => <p key={w} className="mb-2 text-warn">{w}</p>)}{s.originality.nearest?.length ? <ul>{s.originality.nearest.map((n) => <li key={n.id} className="flex justify-between gap-3"><Link className="truncate underline" href={`/geschichte/${n.id}`}>{n.title}</Link><span className="tabular-nums">{Math.round(n.similarity * 100)} %</span></li>)}</ul> : <p className="text-soft">Noch keine anderen Geschichten zum Vergleichen.</p>}<p className="mt-2 text-sm text-soft">Verglichen wird nur mit deiner eigenen Bibliothek, nicht mit dem Internet.</p></Card>
      {!!cast.size && <Card><CardTitle side={<Link href="/charaktere" className="underline">Bearbeiten</Link>}>Figuren</CardTitle><ul className="grid gap-3">{chars?.filter((c) => cast.has(c.id)).map((c) => <li key={c.id} className="flex items-center gap-3"><Thumb src={c.reference} className="w-10" /><div className="min-w-0"><p className="font-medium">{c.name}</p><p className="truncate text-sm text-soft">{c.clothing}</p></div></li>)}</ul></Card>}
    </div>
  </div>;
}
