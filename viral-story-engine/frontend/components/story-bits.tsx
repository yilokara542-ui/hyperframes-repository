"use client";
import { ImageOff, X } from "lucide-react";
import Link from "next/link";
import { cancelJob } from "./app";
import { Badge, Button, cn, Progress } from "./ui";
import type { Job, StoryRow } from "@/lib/api";
import { day, GENRE, JOB, RELATION, sec, STATUS } from "@/lib/labels";

export const StatusBadge = ({ status }: { status: string }) => <Badge tone={status === "freigegeben" ? "good" : status === "fertig" ? "dark" : status === "produktion" ? "warn" : status === "fehler" ? "bad" : "neutral"}>{STATUS[status] ?? status}</Badge>;
export const ScoreBadge = ({ score }: { score: number | null }) => (score == null ? null : <Badge tone={score >= 75 ? "good" : "warn"} title="Story-Bewertung von 0 bis 100, keine Vorhersage der Reichweite">{score} Punkte</Badge>);

export function JobBar({ job, className }: { job: Job; className?: string }) {
  return <div className={cn("rounded-lg border border-signal/40 bg-paper p-4", className)}><div className="mb-2 flex items-center justify-between gap-3"><p className="min-w-0 truncate font-medium">{JOB[job.kind] ? `${JOB[job.kind]}: ` : ""}{job.message}</p><span className="tabular-nums text-soft">{job.progress} %</span>{job.id && <Button size="sm" onClick={() => cancelJob(job.id)}><X />Abbrechen</Button>}</div><Progress value={job.progress} /></div>;
}
export function Thumb({ src, className }: { src: string | null; className?: string }) {
  return <div className={cn("grid aspect-[9/16] place-items-center overflow-hidden rounded-md bg-[#0a1413] text-white/40", className)}>{src ? <img src={src} alt="" className="size-full object-cover" loading="lazy" /> : <ImageOff className="size-5" />}</div>;
}
export function StoryCard({ s }: { s: StoryRow }) {
  return <Link href={`/geschichte/${s.id}`} className="group grid min-w-0 grid-cols-[72px_minmax(0,1fr)] gap-4 rounded-lg border bg-paper p-3 hover:border-pine"><Thumb src={s.thumbnail} />
    <div className="flex min-w-0 flex-col"><h3 className="line-clamp-2 font-semibold group-hover:underline">{s.title}</h3><p className="mt-0.5 text-sm text-soft">{GENRE[s.genre]}, {sec(s.duration_s ?? s.length_s)}{s.structure !== "einzel" && `, Teil ${s.part}`}</p><div className="mt-auto flex flex-wrap gap-1.5 pt-2"><StatusBadge status={s.status} /><ScoreBadge score={s.score} />{s.relation && <Badge>{RELATION[s.relation]}</Badge>}</div><p className="mt-1.5 text-sm text-soft">{day(s.updated_at)}</p></div></Link>;
}
