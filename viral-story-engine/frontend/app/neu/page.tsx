"use client";
import { ArrowLeft, Lightbulb, PenLine } from "lucide-react";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useCallback, useEffect, useState } from "react";
import { useJob, useUi } from "@/components/app";
import { JobBar } from "@/components/story-bits";
import { Badge, Button, Card, Choice, Chips, Field, Head, Input, Notice, Spinner, Textarea } from "@/components/ui";
import { api, useApi, type Character, type Job } from "@/lib/api";
import { GENRE, LANGUAGE, LENGTHS, PERSPECTIVE, STRUCTURE, TENSION } from "@/lib/labels";

type P = { idea: string; genre: string; length_s: number; tension: string; structure: string; perspective: string; language: string; character_ids: string[] };
const START: P = { idea: "", genre: "mystery", length_s: 60, tension: "hoch", structure: "einzel", perspective: "du", language: "de", character_ids: [] };

function New() {
  const router = useRouter(), tid = useSearchParams().get("vorlage");
  const { run, say } = useUi();
  const { data: templates } = useApi("/templates");
  const { data: chars } = useApi<Character[]>("/characters");
  const { data: cfg } = useApi("/settings");
  const [p, setP] = useState<P>(START);
  const [ideas, setIdeas] = useState<any[] | null>(null);
  const [saving, setSaving] = useState(false);
  const set = (x: Partial<P>) => setP((o) => ({ ...o, ...x }));
  useEffect(() => { const t = templates?.find((x: any) => x.id === tid); if (t) setP({ ...START, ...t.params }); }, [templates, tid]);
  const { job, follow } = useJob(useCallback((j: Job) => { setIdeas(j.result.ideas); window.scrollTo({ top: 0 }); }, []));
  const demo = cfg && !cfg.integrations.llm.find((x: any) => x.id === "anthropic")?.ready;

  const find = () => run(async () => follow(await api("/ideas", { json: { ...p, count: 5 } })));
  const create = (idea?: any) => run(async () => {
    setSaving(true);
    try {
      const s = await api("/stories", { json: { ...p, ...(idea ? { title: idea.title, hook: idea.hook, concept: idea.concept, twist: idea.twist, pattern: idea.pattern } : {}) } });
      await api(`/stories/${s.id}/write?split=true`, { method: "POST" });
      router.push(`/geschichte/${s.id}`);
    } finally { setSaving(false); }
  });
  const saveTemplate = () => run(async () => { const name = window.prompt("Name der Vorlage"); if (!name) return; await api("/templates", { json: { name, description: "Eigene Vorlage", params: p } }); say("Vorlage gespeichert"); });

  if (ideas) return <>
    <Head title="Wähle eine Geschichte" text={`${GENRE[p.genre]}, ${p.length_s} Sekunden, ${STRUCTURE[p.structure]}`}><Button onClick={() => setIdeas(null)}><ArrowLeft />Zurück</Button><Button busy={!!job} onClick={find}><Lightbulb />Fünf neue Ideen</Button></Head>
    {job && <JobBar job={job} className="mb-4" />}
    <ol className="grid gap-4 lg:grid-cols-2">{ideas.map((i, k) => <li key={k} className="min-w-0"><Card className="flex h-full flex-col">
      <p className="text-xl leading-snug font-semibold text-balance">{i.hook}</p><p className="mt-2 font-medium text-soft">{i.title}</p><p className="mt-2">{i.concept}</p>
      <details className="mt-3"><summary className="text-soft underline">Twist verraten</summary><p className="mt-1">{i.twist}</p></details>
      {!i.check.ok && <Notice className="mt-3">{i.check.warnings.join(". ")}</Notice>}
      <div className="mt-auto flex items-center justify-between gap-3 pt-4"><Badge>{i.pattern}</Badge><Button variant="primary" busy={saving} onClick={() => create(i)}>Diese Geschichte schreiben</Button></div></Card></li>)}</ol>
  </>;

  return <>
    <Head title="Neue Story" text="Beschreibe eine Situation, oder lass das Feld leer und wähle nur Genre und Länge." />
    {demo && <Notice className="mb-5">Claude ist noch nicht verbunden. Der Demo-Autor setzt Geschichten aus festen Bausteinen zusammen, damit du den Ablauf kostenlos testen kannst. Richtig neue Geschichten entstehen erst mit ANTHROPIC_API_KEY.</Notice>}
    {job && <JobBar job={job} className="mb-5" />}
    <Card className="grid gap-6 p-5 sm:p-7">
      <Field label="Deine Idee"><Textarea value={p.idea} maxLength={2000} onChange={(e) => set({ idea: e.target.value })} className="min-h-32 text-lg" placeholder="Du bist nachts allein in einem Zug. Eine Nachricht kommt von jemandem, der behauptet, neben dir zu sitzen. Doch dein Abteil ist leer." /></Field>
      <Choice label="Genre" options={Object.entries(GENRE)} value={p.genre} onChange={(genre) => set({ genre })} />
      <Choice label="Länge" options={LENGTHS.map((l) => [l, `${l} Sek.`])} value={p.length_s} onChange={(length_s) => set({ length_s })} />
      <div className="grid gap-6 md:grid-cols-2"><Choice label="Spannung" options={Object.entries(TENSION)} value={p.tension} onChange={(tension) => set({ tension })} /><Choice label="Aufbau" options={Object.entries(STRUCTURE)} value={p.structure} onChange={(structure) => set({ structure })} /><Choice label="Perspektive" options={Object.entries(PERSPECTIVE)} value={p.perspective} onChange={(perspective) => set({ perspective })} /><Choice label="Sprache" options={Object.entries(LANGUAGE)} value={p.language} onChange={(language) => set({ language })} /></div>
      {!!chars?.length && <Chips label="Bekannte Figuren einsetzen (freiwillig)" options={Object.fromEntries(chars.map((c) => [c.id, c.name]))} value={p.character_ids} onChange={(character_ids) => set({ character_ids: character_ids.slice(0, 6) })} />}
      <div className="flex flex-wrap gap-2 border-t pt-5"><Button variant="primary" busy={!!job} onClick={find}><Lightbulb />Fünf Ideen entwickeln</Button><Button busy={saving} disabled={!p.idea.trim()} onClick={() => create()}><PenLine />Direkt aus meiner Idee schreiben</Button><Button variant="ghost" className="sm:ml-auto" onClick={saveTemplate}>Als Vorlage speichern</Button></div>
    </Card>
  </>;
}
export default function Page() { return <Suspense fallback={<Spinner />}><New /></Suspense>; }
