"use client";
import { Play } from "lucide-react";
import Link from "next/link";
import type { TabProps } from "@/app/geschichte/[id]/[[...tab]]/page";
import { useApi } from "@/lib/api";
import { sec, VOICE } from "@/lib/labels";
import { Button, Card, CardTitle, Empty, Field, Notice, Range, Select, Switch } from "./ui";

export function VoiceTab({ s, job, start, save }: TabProps) {
  const o = s.options, set = (x: Partial<typeof o>) => save(`/stories/${s.id}`, { options: { ...o, ...x } });
  const { data: snd } = useApi("/sounds"), { data: cfg } = useApi("/settings");
  const eleven = cfg?.integrations.tts.find((x: any) => x.id === "elevenlabs")?.ready;
  if (!s.scenes.length) return <Empty title="Noch keine Szenen">Die Stimme wird je Szene erzeugt. Teile das Skript zuerst in Szenen auf.</Empty>;
  return <div className="grid items-start gap-6 xl:grid-cols-[minmax(0,1fr)_22rem]">
    <Card><CardTitle>Text und Hörproben</CardTitle><p className="mb-3 text-soft">Höre einzelne Szenen an, bevor du das ganze Video produzierst.</p>
      <ol className="divide-y">{s.scenes.map((x) => <li key={x.id} className="grid gap-2 py-3 sm:grid-cols-[2rem_minmax(0,1fr)_15rem] sm:items-center sm:gap-4"><span className="font-semibold tabular-nums">{x.number}</span><p>{x.voice_over || <span className="text-soft">Ohne Text</span>}</p><div className="flex items-center gap-2">{x.voice ? <audio key={x.voice} src={x.voice} controls preload="none" className="h-9 min-w-0 flex-1" /> : <span className="flex-1 text-sm text-soft">Noch nicht erzeugt</span>}<Button size="icon" aria-label={`Szene ${x.number} sprechen`} title="Stimme erzeugen" disabled={!!job || !x.voice_over} onClick={() => start(`/stories/${s.id}/scenes/${x.id}/stimme?again=${!!x.voice}`)}><Play /></Button></div></li>)}</ol></Card>
    <div className="grid gap-6">
      <Card className="grid gap-4"><CardTitle>Stimme</CardTitle>{cfg && !eleven && <Notice>Ohne ElevenLabs spricht eine einfache Computerstimme. Sie eignet sich nur zum Testen. <Link href="/einstellungen" className="underline">Verbinden</Link></Notice>}
        <Field label="Stimmtyp" hint={eleven ? <Link href="/einstellungen" className="underline">Welche Stimme dahintersteht, legst du in den Einstellungen fest.</Link> : undefined}><Select options={VOICE} value={o.voice} onChange={(e) => set({ voice: e.target.value })} /></Field>
        <Range label="Tempo" min={0.7} max={1.2} step={0.05} value={o.speed} show={(v) => `${v.toLocaleString("de-DE")}×`} onCommit={(speed) => set({ speed })} /><p className="text-sm text-soft">Gesprochene Länge: {sec(s.duration_s)}</p></Card>
      <Card className="grid gap-3"><CardTitle>Musik und Geräusche</CardTitle><Switch label="Geräusche" checked={o.sounds} onChange={(sounds) => set({ sounds })} /><Switch label="Hintergrundmusik" checked={o.music} onChange={(music) => set({ music })} />
        {o.music && <><Range label="Lautstärke der Musik" min={0} max={1} step={0.1} value={o.music_volume} show={(v) => `${Math.round(v * 100)} %`} onCommit={(music_volume) => set({ music_volume })} /><Field label="Musik"><Select options={[["", "Automatisch passend zur Szene"], ...(snd?.own ?? []).filter((x: any) => x.kind === "music").map((x: any) => [x.id, x.meta.name] as [string, string])]} value={o.music_asset_id ?? ""} onChange={(e) => set({ music_asset_id: e.target.value || null })} /></Field></>}
        <p className="text-sm text-soft">Während gesprochen wird, werden Musik und Geräusche automatisch leiser. Die eingebauten Klänge erzeugt die Anwendung selbst, sie sind frei nutzbar. Eigene Musik lädst du in den <Link className="underline" href="/einstellungen">Einstellungen</Link> hoch.</p></Card>
    </div>
  </div>;
}
