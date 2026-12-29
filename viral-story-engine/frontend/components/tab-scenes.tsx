"use client";
import { ArrowRight, ImagePlus, Mic, RefreshCw, Upload, Wand2 } from "lucide-react";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import type { TabProps } from "@/app/geschichte/[id]/[[...tab]]/page";
import { api, useApi, type Character, type Scene } from "@/lib/api";
import { EFFECT, INTENSITY, MOOD, MOVE, sec, SECTION, SOUND, SPEED, TONE, TRANSITION } from "@/lib/labels";
import { useUi } from "./app";
import { Thumb } from "./story-bits";
import { Badge, Button, buttonClass, Card, Chips, cn, Empty, Field, Input, Select, Textarea } from "./ui";

export function ScenesTab(p: TabProps) {
  const { s, job, start } = p;
  const [pick, setPick] = useState<string | null>(null);
  const sc = s.scenes.find((x) => x.id === pick) ?? s.scenes[0];
  if (!sc) return <Empty title="Noch keine Szenen">{s.script.beats?.length ? <><p className="mb-4">Das Skript wird in Bilder zerlegt, mit Kamera, Licht, Geräuschen und Bewegung.</p><Button variant="primary" disabled={!!job} onClick={() => start(`/stories/${s.id}/split`)}>In Szenen aufteilen</Button></> : "Schreibe zuerst das Skript."}</Empty>;
  const total = s.scenes.at(-1)!.end;
  return <div className="grid gap-5">
    <ol className="flex gap-1.5 overflow-x-auto pb-2" aria-label="Szenen">{s.scenes.map((x) => <li key={x.id} style={{ flex: `${Math.max(1, x.end - x.start)} 0 84px` }}><button type="button" aria-pressed={x.id === sc.id} onClick={() => setPick(x.id)} className={cn("block h-full w-full rounded-md border-2 bg-paper p-1 text-left", x.id === sc.id ? "border-signal" : "border-transparent hover:border-line")}><div className="h-28 overflow-hidden rounded bg-[#0a1413]">{x.image && <img src={x.image} alt="" className="size-full object-cover" />}</div><span className="mt-1 flex justify-between px-1 text-sm tabular-nums"><b>{x.number}</b><span className="text-soft">{(x.end - x.start).toLocaleString("de-DE", { maximumFractionDigits: 1 })} s</span></span></button></li>)}</ol>
    <SceneEditor key={sc.id} {...p} sc={sc} />
    <div className="flex flex-wrap items-center gap-3"><Link href={`/geschichte/${s.id}/video`} className={buttonClass({ variant: "primary" })}>Weiter zum Video<ArrowRight /></Link><span className="text-soft">{s.scenes.length} Szenen, {sec(total)}. Die genauen Zeiten folgen der fertigen Stimme.</span></div>
  </div>;
}

function SceneEditor({ s, sc, job, start, save, mutate }: TabProps & { sc: Scene }) {
  const { run, say } = useUi(), { data: chars } = useApi<Character[]>("/characters");
  const [e, setE] = useState(sc), dirty = useRef(false);
  const set = (x: Partial<Scene>) => { dirty.current = true; setE((o) => ({ ...o, ...x })); };
  useEffect(() => { if (!dirty.current) setE(sc); }, [sc]);
  const url = `/stories/${s.id}/scenes/${sc.id}`, off = !!job;
  const store = async () => {
    const { voice_over, action, image_description, camera, character_ids, emotion, lighting, background, sounds, music_mood, transition, animation: { move, intensity, effects, instruction }, speech: { speed, tone } } = e;
    const r = await save(url, { voice_over, action, image_description, camera, character_ids, emotion, lighting, background, sounds, music_mood, transition, animation: { move, intensity, effects, instruction }, speech: { speed, tone } });
    if (r) { dirty.current = false; say("Szene gespeichert"); }
    return !!r;
  };
  const make = async (what: string) => { if (!dirty.current || (await store())) start(`${url}/${what}`); };
  const send = (what: string, f?: File) => f && run(async () => { const form = new FormData(); form.append("file", f); mutate(await api(`${url}/upload/${what}`, { form }), false); say(what === "bild" ? "Bild übernommen" : "Clip übernommen"); });
  const text = (k: "action" | "image_description" | "background", l: string, hint?: string) => <Field label={l} hint={hint}><Textarea className="min-h-16" value={e[k]} onChange={(x) => set({ [k]: x.target.value })} /></Field>;
  const line = (k: "camera" | "lighting" | "emotion", l: string) => <Field label={l}><Input value={e[k]} onChange={(x) => set({ [k]: x.target.value })} /></Field>;
  return <div className="grid items-start gap-6 lg:grid-cols-[17rem_minmax(0,1fr)]">
    <div className="grid gap-3 lg:sticky lg:top-6">{sc.clip ? <video key={sc.clip} src={sc.clip} poster={sc.image ?? undefined} controls loop muted playsInline className="mx-auto aspect-[9/16] w-full max-w-72 rounded-lg" /> : <Thumb src={sc.image} className="mx-auto w-full max-w-72 rounded-lg" />}
      {sc.voice && <audio key={sc.voice} src={sc.voice} controls className="w-full" />}
      <div className="grid gap-2"><Button disabled={off} onClick={() => make("bild")}><RefreshCw />{sc.image ? "Bild neu generieren" : "Bild generieren"}</Button><Button disabled={off} onClick={() => make("animation")}><Wand2 />{sc.clip ? "Animation neu generieren" : "Szene animieren"}</Button><Button disabled={off} onClick={() => make("stimme")}><Mic />{sc.voice ? "Stimme neu sprechen" : "Stimme erzeugen"}</Button></div>
      <details className="rounded-md border bg-paper px-3 py-2"><summary className="font-medium">Eigene Datei verwenden</summary><div className="grid gap-2 py-2"><label className={buttonClass({ size: "sm" })}><ImagePlus />Bild hochladen<input type="file" accept="image/*" className="sr-only" onChange={(x) => send("bild", x.target.files?.[0])} /></label><label className={buttonClass({ size: "sm" })}><Upload />Videoclip hochladen<input type="file" accept="video/*" className="sr-only" onChange={(x) => send("clip", x.target.files?.[0])} /></label>{sc.locked && <Button size="sm" variant="ghost" onClick={() => run(async () => mutate(await api(`${url}/upload`, { method: "DELETE" }), false))}>Eigene Datei entfernen</Button>}</div></details></div>
    <Card className="grid gap-5 p-5 sm:p-7"><div className="flex flex-wrap items-center justify-between gap-3"><h2 className="text-xl font-semibold">Szene {sc.number} <span className="font-normal text-soft">{sec(sc.start)} bis {sec(sc.end)}</span></h2><div className="flex items-center gap-2"><Badge tone="dark">{SECTION[sc.section]}</Badge><Button variant="primary" size="sm" disabled={off} onClick={store}>Speichern</Button></div></div>
      <Field label="Gesprochener Text"><Textarea className="text-lg" value={e.voice_over} maxLength={2000} onChange={(x) => set({ voice_over: x.target.value })} /></Field>
      <div className="grid gap-4 sm:grid-cols-2"><Field label="Sprechtempo"><Select options={SPEED} value={e.speech.speed} onChange={(x) => set({ speech: { ...e.speech, speed: x.target.value } })} /></Field><Field label="Sprechweise"><Select options={TONE} value={e.speech.tone} onChange={(x) => set({ speech: { ...e.speech, tone: x.target.value } })} /></Field></div>
      {text("action", "Handlung")}{text("image_description", "Bildbeschreibung", "Am besten auf Englisch, das verstehen Bildmodelle genauer.")}{text("background", "Ort und Hintergrund")}
      <div className="grid gap-4 sm:grid-cols-3">{line("camera", "Kamera")}{line("lighting", "Licht")}{line("emotion", "Emotion")}</div>
      {!!chars?.length && <Chips label="Figuren im Bild" options={Object.fromEntries(chars.map((c) => [c.id, c.name]))} value={e.character_ids} onChange={(character_ids) => set({ character_ids })} />}
      <hr /><div className="grid gap-4 sm:grid-cols-3"><Field label="Kamerabewegung"><Select options={MOVE} value={e.animation.move} onChange={(x) => set({ animation: { ...e.animation, move: x.target.value } })} /></Field><Field label="Stärke"><Select options={INTENSITY} value={e.animation.intensity} onChange={(x) => set({ animation: { ...e.animation, intensity: x.target.value } })} /></Field><Field label="Übergang in diese Szene"><Select options={TRANSITION} value={e.transition} onChange={(x) => set({ transition: x.target.value })} /></Field></div>
      <Chips label="Umgebungseffekte" options={EFFECT} value={e.animation.effects} onChange={(effects) => set({ animation: { ...e.animation, effects } })} />
      <Field label="Bewegung der Figuren" hint="Wirkt nur mit KI-Animation (Runway). Die lokale Animation bewegt Kamera, Licht und Wetter."><Input value={e.animation.instruction} onChange={(x) => set({ animation: { ...e.animation, instruction: x.target.value } })} /></Field>
      <hr /><Chips label="Geräusche" options={SOUND} value={e.sounds} onChange={(sounds) => set({ sounds: sounds.slice(0, 3) })} />
      <Field label="Musikstimmung" className="sm:max-w-60"><Select options={MOOD} value={e.music_mood} onChange={(x) => set({ music_mood: x.target.value })} /></Field>
      <details><summary className="font-medium">Vollständiger Bild-Prompt</summary><pre className="mt-2 max-h-72 overflow-auto rounded-md bg-desk p-3 text-sm whitespace-pre-wrap">{sc.image_prompt}</pre></details></Card>
  </div>;
}
