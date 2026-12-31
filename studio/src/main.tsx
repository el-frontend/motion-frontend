import React, { useCallback, useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  ArrowDownToLine,
  ArrowLeft,
  ArrowRight,
  AudioLines,
  Check,
  CheckCheck,
  ChevronDown,
  CircleHelp,
  Clapperboard,
  Clock3,
  FileVideo,
  History,
  Layers3,
  LoaderCircle,
  MessageSquare,
  Pause,
  Play,
  Plus,
  Redo2,
  RefreshCw,
  Scissors,
  Settings2,
  ShieldCheck,
  Sparkles,
  Square,
  Trash2,
  Undo2,
  Upload,
  Volume2,
  X,
} from "lucide-react";
import "./styles.css";

type Scene = {
  kind: string;
  duration: number;
  titleLines?: string[];
  headline?: string;
  hero?: string;
  heroLabel?: string;
  secondLabel?: string;
  secondLines?: string[];
  detail?: string;
  source?: string;
  narration?: string;
  voiceDirty?: boolean;
  audio?: string;
  voiceDuration?: number;
  audioOffset?: number;
  design?: { headlineScale?: number; [key: string]: unknown };
  [key: string]: any;
};
type Caption = {
  start: number;
  end: number;
  text: string;
  [key: string]: unknown;
};
type Episode = { scenes: Scene[]; audioMaster?: string; [key: string]: any };
type Project = {
  id: string;
  title: string;
  editable: boolean;
  styleId: string | null;
  episode: Episode | null;
  captions: Caption[];
  revision: number | string;
  updatedAt?: string;
  mediaUrl?: string;
  thumbnailUrl?: string;
  lastExport?: any;
};
type Style = {
  id: string;
  name: string;
  description: string;
  previewUrl?: string;
  posterUrl?: string;
  colors?: string[];
};
type Draft = Pick<Project, "title" | "styleId" | "episode" | "captions">;
type Job = {
  id: string;
  projectId: string;
  type: string;
  status: string;
  progress: number;
  logs: string[];
  result?: any;
  error?: string;
};
type Companion = {
  mode?: "companion";
  connected: boolean;
  threadId?: string;
  title?: string;
  voiceProvider?: string;
  keyRequired?: boolean;
  error?: string;
  status?: string;
};
type Chat = Partial<Companion> & {
  messages: {
    id: string;
    role?: string;
    content?: string;
    message?: string;
    context?: any;
    status?: string;
    note?: string;
    error?: string;
    notice?: string;
  }[];
};
const emptyChat: Chat = { messages: [] };
const lastProjectKey = "motion-studio:last-project";
function preferredProjectIds() {
  const ids = [new URL(window.location.href).searchParams.get("project")];
  try {
    ids.push(window.localStorage.getItem(lastProjectKey));
  } catch {}
  return [...ids, "noticias-ia-2026-11-16"].filter(Boolean);
}
function rememberProject(id: string) {
  try {
    window.localStorage.setItem(lastProjectKey, id);
  } catch {}
  const url = new URL(window.location.href);
  url.searchParams.set("project", id);
  window.history.replaceState(window.history.state, "", url);
}
const clone = <T,>(v: T): T => structuredClone(v);
const signature = (v: unknown) => JSON.stringify(v);
const toDraft = (p: Project): Draft => ({
  title: p.title,
  styleId: p.styleId,
  episode: clone(p.episode),
  captions: clone(p.captions || []),
});
const fmt = (seconds: number) =>
  `${Math.floor(seconds / 60)
    .toString()
    .padStart(2, "0")}:${Math.floor(seconds % 60)
    .toString()
    .padStart(2, "0")}`;
const labelScene = (scene: Scene, i: number) =>
  scene.titleLines?.join(" ") ||
  scene.headline ||
  (scene.kind === "outro"
    ? "Cierre"
    : scene.kind === "intro"
      ? "Apertura"
      : `Escena ${i + 1}`);
const kindLabel: Record<string, string> = {
  intro: "APERTURA",
  metric: "DATO",
  equation: "MODELOS",
  diagram: "HERRAMIENTAS",
  alert: "ATENCIÓN",
  outro: "CIERRE",
};
class ApiError extends Error {
  status: number;
  data: any;
  constructor(status: number, data: any) {
    super(data?.error || data?.message || `Error ${status}`);
    this.status = status;
    this.data = data;
  }
}
async function api<T = any>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(path, {
    ...options,
    headers: { "Content-Type": "application/json", ...options?.headers },
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new ApiError(res.status, data);
  return data;
}
const post = (body: unknown): RequestInit => ({
  method: "POST",
  body: JSON.stringify(body),
});
function IconButton({
  label,
  children,
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement> & { label: string }) {
  return (
    <button className="icon-button" title={label} aria-label={label} {...props}>
      {children}
    </button>
  );
}
function Modal({
  title,
  eyebrow,
  onClose,
  children,
  wide,
}: {
  title: string;
  eyebrow?: string;
  onClose: () => void;
  children: React.ReactNode;
  wide?: boolean;
}) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const previous = document.activeElement as HTMLElement;
    ref.current?.focus();
    const listener = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
      if (e.key === "Tab" && ref.current) {
        const nodes = [
          ...ref.current.querySelectorAll<HTMLElement>(
            'button:not(:disabled), input, textarea, select, [tabindex="0"]',
          ),
        ];
        const first = nodes[0],
          last = nodes.at(-1);
        if (e.shiftKey && document.activeElement === first) {
          e.preventDefault();
          last?.focus();
        } else if (!e.shiftKey && document.activeElement === last) {
          e.preventDefault();
          first?.focus();
        }
      }
    };
    document.addEventListener("keydown", listener);
    return () => {
      document.removeEventListener("keydown", listener);
      previous?.focus();
    };
  }, []);
  return (
    <div
      className="modal-backdrop"
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div
        ref={ref}
        role="dialog"
        aria-modal="true"
        aria-label={title}
        tabIndex={-1}
        className={`modal ${wide ? "wide" : ""}`}
      >
        <header>
          <div>
            {eyebrow && <span className="eyebrow">{eyebrow}</span>}
            <h2>{title}</h2>
          </div>
          <IconButton label="Cerrar" onClick={onClose}>
            <X size={20} />
          </IconButton>
        </header>
        {children}
      </div>
    </div>
  );
}

function App() {
  const [projects, setProjects] = useState<Project[]>([]),
    [styles, setStyles] = useState<Style[]>([]);
  const [project, setProject] = useState<Project | null>(null),
    [draft, setDraft] = useState<Draft | null>(null);
  const [loading, setLoading] = useState(true),
    [error, setError] = useState(""),
    [saveState, setSaveState] = useState("saved"),
    [conflict, setConflict] = useState<Project | null>(null);
  const [sceneIndex, setSceneIndex] = useState(0),
    [time, setTime] = useState(0),
    [playing, setPlaying] = useState(false),
    [muted, setMuted] = useState(false);
  const [tab, setTab] = useState<"edit" | "chat">("edit"),
    [editTab, setEditTab] = useState<"text" | "captions" | "voice">("text");
  const [modal, setModal] = useState<"new" | "settings" | "history" | null>(
      null,
    ),
    [history, setHistory] = useState<any[]>([]);
  const [undo, setUndo] = useState<Draft[]>([]),
    [redo, setRedo] = useState<Draft[]>([]),
    [previewHtml, setPreviewHtml] = useState(""),
    [previewBusy, setPreviewBusy] = useState(false);
  const [layoutIssues, setLayoutIssues] = useState<
    { message: string; [key: string]: unknown }[]
  >([]);
  const [chat, setChat] = useState<Chat>(emptyChat),
    [message, setMessage] = useState(""),
    [chatBusy, setChatBusy] = useState(false);
  const [job, setJob] = useState<Job | null>(null),
    [showLogs, setShowLogs] = useState(false),
    [captionIndex, setCaptionIndex] = useState<number | null>(null);
  const [companion, setCompanion] = useState<Companion | null>(null);
  const [voiceRequestBusy, setVoiceRequestBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [newForm, setNewForm] = useState({
      title: "",
      brief: "",
      styleId: "",
      duration: 60,
    }),
    [creating, setCreating] = useState(false);
  const iframe = useRef<HTMLIFrameElement>(null),
    audio = useRef<HTMLAudioElement>(null),
    stage = useRef<HTMLDivElement>(null),
    chatEnd = useRef<HTMLDivElement>(null);
  const [previewScale, setPreviewScale] = useState(0.25);
  const projectRef = useRef(project),
    draftRef = useRef(draft),
    timeRef = useRef(time),
    dirtyRef = useRef(false),
    savePromise = useRef<Promise<Project | null> | null>(null),
    openGeneration = useRef(0);
  projectRef.current = project;
  draftRef.current = draft;
  timeRef.current = time;
  const scenes = draft?.episode?.scenes || [],
    scene = scenes[sceneIndex];
  const duration = scenes.reduce((n, s) => n + Number(s.duration || 0), 0);
  const starts = scenes.map((_, i) =>
    scenes.slice(0, i).reduce((n, s) => n + Number(s.duration || 0), 0),
  );
  const dirty = Boolean(
    project && draft && signature(draft) !== signature(toDraft(project)),
  );
  dirtyRef.current = dirty;
  const activeStyle = styles.find((s) => s.id === draft?.styleId);
  const captionErrors = (draft?.captions || []).flatMap((c, i, a) =>
    c.start < 0 ||
    c.end <= c.start ||
    c.end > duration + 0.000001 ||
    (i > 0 && c.start < a[i - 1].end - 0.000001)
      ? [
          `Fragmento ${i + 1}: revisa los tiempos${i > 0 && c.start < a[i - 1].end ? " y el solapamiento" : ""}.`,
        ]
      : [],
  );
  const activeJob = !!job && ["queued", "running"].includes(job.status);
  const refreshProjects = () =>
    api("/api/projects").then((data) => setProjects(data.projects || []));
  const loadChat = useCallback(async (id: string) => {
    try {
      const data = await api<Chat>(`/api/projects/${id}/chat`);
      if (projectRef.current?.id === id) {
        setChat({ ...emptyChat, ...data });
        if (data.mode === "companion" && typeof data.connected === "boolean") {
          setCompanion((previous) => ({
            ...previous,
            mode: "companion",
            connected: data.connected!,
            threadId: data.threadId,
            title: data.title,
            status: data.status,
            error: data.error,
          }));
        }
      }
    } catch (e) {
      console.error(e);
    }
  }, []);
  const adoptProject = (
    p: Project,
    resetHistory = true,
    recordExternal = false,
  ) => {
    const previous = draftRef.current;
    const next = toDraft(p);
    if (
      recordExternal &&
      !resetHistory &&
      projectRef.current?.id === p.id &&
      !dirtyRef.current &&
      previous &&
      signature(previous) !== signature(next)
    ) {
      setUndo((values) => [...values.slice(-49), clone(previous)]);
      setRedo([]);
    }
    projectRef.current = p;
    draftRef.current = next;
    setProject(p);
    setDraft(next);
    setConflict(null);
    setSaveState("saved");
    setSceneIndex((previous) =>
      Math.min(previous, Math.max(0, (p.episode?.scenes.length || 1) - 1)),
    );
    setCaptionIndex((previous) =>
      previous !== null && previous >= (p.captions?.length || 0)
        ? null
        : previous,
    );
    const end =
      p.episode?.scenes.reduce(
        (sum, item) => sum + Number(item.duration || 0),
        0,
      ) || 0;
    if (timeRef.current > end) {
      timeRef.current = end;
      setTime(end);
    }
    if (resetHistory) {
      setUndo([]);
      setRedo([]);
    }
  };
  const openProject = async (id: string) => {
    const generation = ++openGeneration.current;
    setLoading(true);
    setPlaying(false);
    setError("");
    setNotice("");
    try {
      if (dirtyRef.current) {
        const saved = await save();
        if (!saved) {
          setLoading(false);
          return;
        }
      }
      setPreviewHtml("");
      setLayoutIssues([]);
      setTime(0);
      setSceneIndex(0);
      setCaptionIndex(null);
      setChat(emptyChat);
      const p = await api<Project>(`/api/projects/${id}`);
      if (generation !== openGeneration.current) return;
      adoptProject(p);
      const initialFrame = Math.min(
        0.8,
        Number(p.episode?.scenes[0]?.duration || 0) / 3,
      );
      setTime(initialFrame);
      timeRef.current = initialFrame;
      rememberProject(id);
      setJob(null);
      await loadChat(id);
    } catch (e) {
      if (generation === openGeneration.current) setError((e as Error).message);
    } finally {
      if (generation === openGeneration.current) setLoading(false);
    }
  };
  useEffect(() => {
    Promise.all([api("/api/projects"), api("/api/styles")])
      .then(([p, s]) => {
        setProjects(p.projects || []);
        setStyles(s.styles || []);
        const first =
          preferredProjectIds()
            .map((id) => p.projects?.find((item: Project) => item.id === id))
            .find(Boolean) || p.projects?.[0];
        if (first) void openProject(first.id);
        else setLoading(false);
      })
      .catch((e) => {
        setError(e.message);
        setLoading(false);
      });
  }, []);
  useEffect(() => {
    void refreshCompanion();
  }, []);
  const edit = (fn: (d: Draft) => void) => {
    if (!draftRef.current || !projectRef.current?.editable) return;
    const previous = clone(draftRef.current);
    const next = clone(previous);
    fn(next);
    if (signature(previous) === signature(next)) return;
    setUndo((v) => [...v.slice(-49), previous]);
    setRedo([]);
    draftRef.current = next;
    setDraft(next);
    setSaveState("dirty");
  };
  const editScene = (key: string, value: any) =>
    edit((d) => {
      if (d.episode) d.episode.scenes[sceneIndex][key] = value;
    });
  const undoEdit = () => {
    if (!undo.length || !draft) {
      void openHistory();
      return;
    }
    const next = undo.at(-1)!;
    setRedo((r) => [...r, clone(draft)]);
    setUndo((u) => u.slice(0, -1));
    draftRef.current = next;
    setDraft(next);
    setSaveState("dirty");
  };
  const redoEdit = () => {
    if (!redo.length || !draft) return;
    const next = redo.at(-1)!;
    setUndo((u) => [...u, clone(draft)]);
    setRedo((r) => r.slice(0, -1));
    draftRef.current = next;
    setDraft(next);
    setSaveState("dirty");
  };
  async function save(): Promise<Project | null> {
    if (savePromise.current) {
      const result = await savePromise.current;
      if (!result) return null;
      if (dirtyRef.current && !conflict) return save();
      return projectRef.current;
    }
    const p = projectRef.current,
      d = draftRef.current;
    if (!p || !d || !p.editable) return p;
    if (signature(d) === signature(toDraft(p))) return p;
    if (captionErrors.length) {
      setSaveState("invalid");
      return null;
    }
    setSaveState("saving");
    const captured = clone(d);
    const promise = api<Project>(`/api/projects/${p.id}`, {
      method: "PUT",
      body: JSON.stringify({ ...captured, baseRevision: p.revision }),
    })
      .then((next) => {
        if (projectRef.current?.id !== p.id) return next;
        projectRef.current = next;
        setProject(next);
        if (signature(draftRef.current) === signature(captured)) {
          draftRef.current = toDraft(next);
          setDraft(toDraft(next));
          dirtyRef.current = false;
          setSaveState("saved");
        } else setSaveState("dirty");
        void refreshProjects();
        return next;
      })
      .catch((e) => {
        if (e.status === 409) {
          setConflict(e.data.current || e.data.project || null);
          setSaveState("conflict");
        } else {
          setError(e.message);
          setSaveState("error");
        }
        return null;
      })
      .finally(() => {
        savePromise.current = null;
      });
    savePromise.current = promise;
    return promise;
  }
  useEffect(() => {
    if (!dirty || loading || conflict || captionErrors.length) return;
    const timer = window.setTimeout(() => {
      void save();
    }, 1000);
    return () => window.clearTimeout(timer);
  }, [draft, project, loading, conflict]);
  useEffect(() => {
    const listener = (e: BeforeUnloadEvent) => {
      if (dirtyRef.current) {
        e.preventDefault();
        e.returnValue = "";
      }
    };
    window.addEventListener("beforeunload", listener);
    return () => window.removeEventListener("beforeunload", listener);
  }, []);
  useEffect(() => {
    if (!project?.editable || !draft?.episode || captionErrors.length) return;
    let stale = false;
    setPreviewBusy(true);
    const timer = setTimeout(() => {
      api<{ html: string }>(
        "/api/preview",
        post({ projectId: project.id, ...draft }),
      )
        .then((data) => {
          if (!stale) setPreviewHtml(data.html);
        })
        .catch((e) => {
          if (!stale) setError(`Vista previa: ${e.message}`);
        })
        .finally(() => {
          if (!stale) setPreviewBusy(false);
        });
    }, 450);
    return () => {
      stale = true;
      clearTimeout(timer);
    };
  }, [draft, project?.id]);
  useEffect(() => {
    const el = stage.current;
    if (!el) return;
    const observer = new ResizeObserver(([entry]) => {
      const { width, height } = entry.contentRect;
      setPreviewScale(Math.min((width - 48) / 1080, (height - 36) / 1920));
    });
    observer.observe(el);
    return () => observer.disconnect();
  }, [loading, project?.id]);
  const seek = (value: number, select = false) => {
    const next = Math.max(0, Math.min(duration, value));
    setTime(next);
    timeRef.current = next;
    iframe.current?.contentWindow?.postMessage(
      { type: "studio:seek", time: next },
      "*",
    );
    if (select && scenes.length) {
      setSceneIndex(
        Math.max(
          0,
          starts.reduce((found, start, i) => (start <= next ? i : found), 0),
        ),
      );
      setCaptionIndex((previous) => {
        const selected =
          previous === null ? undefined : draftRef.current?.captions[previous];
        return selected && next >= selected.start && next < selected.end
          ? previous
          : null;
      });
    }
    syncAudio(next, playing);
  };
  const selectScene = (index: number) => {
    const selected = scenes[index];
    if (!selected) return;
    setSceneIndex(index);
    setCaptionIndex(null);
    seek(starts[index] + (playing ? 0 : Math.min(0.8, selected.duration / 3)));
  };
  function syncAudio(at: number, play: boolean) {
    const el = audio.current,
      p = projectRef.current,
      d = draftRef.current;
    if (!el || !p || !d?.episode) return;
    const list = d.episode.scenes;
    let start = 0,
      current = list[0];
    for (const item of list) {
      if (at < start + item.duration) {
        current = item;
        break;
      }
      start += item.duration;
    }
    const master =
      d.episode.audioMaster &&
      !list.some(
        (item, i) =>
          item.voiceDirty || item.duration !== p.episode?.scenes[i]?.duration,
      )
        ? d.episode.audioMaster
        : undefined;
    const path = master || current?.audio;
    if (!path) {
      el.pause();
      return;
    }
    const src = path.startsWith("/") ? path : `/files/videos/${p.id}/${path}`;
    const target = master
      ? at
      : Math.max(0, at - start - Number(current?.audioOffset || 0));
    if (el.getAttribute("src") !== src) {
      el.src = src;
      el.currentTime = target;
    } else if (Math.abs(el.currentTime - target) > 0.25)
      el.currentTime = target;
    el.muted = muted;
    const inClip =
      !!master ||
      (at >= start + Number(current?.audioOffset || 0) &&
        (!current?.voiceDuration || target < current.voiceDuration));
    if (play && inClip) void el.play().catch(() => {});
    else el.pause();
  }
  useEffect(() => {
    if (!playing) {
      audio.current?.pause();
      return;
    }
    let frame = 0,
      previous = performance.now();
    syncAudio(timeRef.current, true);
    const tick = (now: number) => {
      const next = Math.min(
        duration,
        timeRef.current + (now - previous) / 1000,
      );
      previous = now;
      timeRef.current = next;
      setTime(next);
      iframe.current?.contentWindow?.postMessage(
        { type: "studio:seek", time: next },
        "*",
      );
      syncAudio(next, true);
      if (next >= duration) {
        setPlaying(false);
        return;
      }
      frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => {
      cancelAnimationFrame(frame);
      audio.current?.pause();
    };
  }, [playing, duration, muted]);
  useEffect(() => {
    const listener = (e: MessageEvent) => {
      if (e.source !== iframe.current?.contentWindow) return;
      if (e.data?.type === "studio:layout" && Array.isArray(e.data.issues)) {
        const issues = e.data.issues
          .filter((issue: any) => typeof issue?.message === "string")
          .slice(0, 20);
        setLayoutIssues((previous) =>
          signature(previous) === signature(issues) ? previous : issues,
        );
      }
      if (
        e.source === iframe.current?.contentWindow &&
        e.data?.type === "studio:ready"
      )
        iframe.current?.contentWindow?.postMessage(
          { type: "studio:seek", time: timeRef.current },
          "*",
        );
    };
    window.addEventListener("message", listener);
    return () => window.removeEventListener("message", listener);
  }, []);
  useEffect(() => {
    const listener = (e: KeyboardEvent) => {
      if (
        (e.target as HTMLElement)?.closest(
          "input, textarea, select, [contenteditable]",
        )
      )
        return;
      if (e.key.toLowerCase() === "n" && !e.metaKey && !e.ctrlKey && !modal) {
        e.preventDefault();
        setModal("new");
      }
      if (e.code === "Space" && !modal) {
        e.preventDefault();
        setPlaying((p) => !p);
      }
      if ((e.metaKey || e.ctrlKey) && e.key === "z") {
        e.preventDefault();
        e.shiftKey ? redoEdit() : undoEdit();
      }
      if ((e.metaKey || e.ctrlKey) && e.key === "s") {
        e.preventDefault();
        void save();
      }
    };
    window.addEventListener("keydown", listener);
    return () => window.removeEventListener("keydown", listener);
  }, [undo, redo, draft, modal]);
  useEffect(() => {
    const events = new EventSource("/api/events");
    events.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (
          data.type === "job" &&
          data.job?.projectId === projectRef.current?.id
        )
          setJob(data.job);
        if (data.type === "chat" && data.projectId === projectRef.current?.id)
          void loadChat(data.projectId);
        if (
          data.type === "project" &&
          data.projectId === projectRef.current?.id
        ) {
          api<Project>(`/api/projects/${data.projectId}`).then(async (next) => {
            if (savePromise.current) {
              const saved = await savePromise.current;
              if (!saved) return;
              next = await api<Project>(`/api/projects/${data.projectId}`);
            }
            if (
              next.id !== projectRef.current?.id ||
              String(next.revision) === String(projectRef.current?.revision)
            )
              return;
            if (dirtyRef.current) {
              setConflict(next);
              setSaveState("conflict");
            } else {
              adoptProject(next, false, true);
              void refreshProjects();
            }
          });
        }
      } catch {}
    };
    return () => events.close();
  }, []);
  useEffect(() => {
    if (!job || !activeJob) return;
    const timer = setInterval(() => {
      api<Job>(`/api/jobs/${job.id}`)
        .then(setJob)
        .catch(() => {});
    }, 1500);
    return () => clearInterval(timer);
  }, [job?.id, activeJob]);
  useEffect(() => {
    if (job?.status === "succeeded" && project) {
      void refreshProjects();
      api<Project>(`/api/projects/${project.id}`).then((next) => {
        if (!dirtyRef.current && projectRef.current?.id === next.id)
          adoptProject(next, false, true);
      });
    }
  }, [job?.id, job?.status]);
  useEffect(() => {
    if (!project?.editable || loading || dirty || saveState !== "saved") return;
    const controller = new AbortController();
    const timer = window.setTimeout(() => {
      void api(`/api/projects/${project.id}/companion/context`, {
        ...post({
          sceneIndex,
          time,
          captionIndex: captionIndex ?? undefined,
          baseRevision: project.revision,
        }),
        signal: controller.signal,
      }).catch(() => {});
    }, 300);
    return () => {
      window.clearTimeout(timer);
      controller.abort();
    };
  }, [
    project?.id,
    project?.editable,
    project?.revision,
    loading,
    dirty,
    saveState,
    sceneIndex,
    time,
    captionIndex,
  ]);
  useEffect(() => {
    chatEnd.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }, [chat.messages.length, chat.messages.at(-1)?.content]);
  async function runJob(type: string, selected = false) {
    setError("");
    const p = await save();
    if (!p) return;
    try {
      const next = await api<Job>(
        `/api/projects/${p.id}/jobs`,
        post({ type, ...(selected ? { sceneIndex } : {}) }),
      );
      setJob(next);
      setShowLogs(true);
    } catch (e) {
      setError((e as Error).message);
    }
  }
  async function openHistory() {
    if (!project) return;
    setModal("history");
    try {
      const data = await api(`/api/projects/${project.id}/history`);
      setHistory(data.versions || []);
    } catch (e) {
      setError((e as Error).message);
    }
  }
  async function restoreVersion(version: any) {
    if (!project) return;
    try {
      const next = await api<Project>(
        `/api/projects/${project.id}/history/${encodeURIComponent(version.id || version.versionId)}/restore`,
        post({ baseRevision: project.revision }),
      );
      if (draft) setUndo((u) => [...u, clone(draft)]);
      adoptProject(next, false);
      setModal(null);
    } catch (e) {
      setError((e as Error).message);
    }
  }
  async function sendChat() {
    if (!message.trim() || !project || chatBusy) return;
    const text = message.trim();
    setChatBusy(true);
    try {
      const saved = await save();
      if (!saved) return;
      const response = await api<Chat>(
        `/api/projects/${project.id}/chat`,
        post({
          message: text,
          context: {
            sceneIndex,
            time: timeRef.current,
            captionIndex: captionIndex ?? undefined,
            baseRevision: saved.revision,
          },
        }),
      );
      setMessage("");
      if (projectRef.current?.id === project.id)
        setChat({ ...emptyChat, ...response });
      setNotice(
        response.messages?.at(-1)?.notice ||
          "Feedback enviado a este chat. La respuesta se lee en Codex.",
      );
      await loadChat(project.id);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setChatBusy(false);
    }
  }
  async function refreshCompanion() {
    try {
      setCompanion(await api<Companion>("/api/companion"));
    } catch (e) {
      setCompanion({ connected: false, error: (e as Error).message });
    }
  }
  async function openSettings() {
    setModal("settings");
    await refreshCompanion();
  }
  async function requestVoice() {
    if (!project || voiceRequestBusy) return;
    setVoiceRequestBusy(true);
    setNotice("");
    try {
      const saved = await save();
      if (!saved) return;
      const context = {
        sceneIndex,
        time: timeRef.current,
        captionIndex: captionIndex ?? undefined,
        baseRevision: saved.revision,
      };
      const response = await api(
        `/api/projects/${project.id}/companion/voice`,
        post({ ...context, context }),
      );
      setNotice(response.message || "Solicitud de voz enviada a este chat.");
      await loadChat(project.id);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setVoiceRequestBusy(false);
    }
  }
  async function createProject(e: React.FormEvent) {
    e.preventDefault();
    setCreating(true);
    try {
      const p = await api<Project>("/api/projects", post(newForm));
      setModal(null);
      await refreshProjects();
      await openProject(p.id);
      setTab("chat");
      await api(
        `/api/projects/${p.id}/chat`,
        post({
          message: `Prepara un borrador de guion estructurado a partir de este resumen. Usa únicamente los hechos suministrados y conserva el estilo elegido. Duración objetivo: ${newForm.duration} segundos.\n\n${newForm.brief}`,
          context: { sceneIndex: 0, time: 0, baseRevision: p.revision },
        }),
      );
      await loadChat(p.id);
      setNewForm({ title: "", brief: "", styleId: "", duration: 60 });
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setCreating(false);
    }
  }
  async function uploadAudio(file: File) {
    if (!project) return;
    try {
      const saved = await save();
      if (!saved) return;
      const buffer = new Uint8Array(await file.arrayBuffer());
      let binary = "";
      for (let i = 0; i < buffer.length; i += 8192)
        binary += String.fromCharCode(...buffer.subarray(i, i + 8192));
      const next = await api<Project>(
        `/api/projects/${project.id}/audio`,
        post({
          sceneIndex,
          filename: file.name,
          base64: btoa(binary),
          baseRevision: saved.revision,
        }),
      );
      adoptProject(next, false, true);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  return (
    <div className="studio-app">
      <header className="topbar">
        <a href="/" className="brand" aria-label="Motion Studio">
          <span className="brand-mark">
            <span />
            <span />
            <span />
          </span>
          <span>
            motion<span className="brand-light">studio</span>
          </span>
        </a>
        <span className="top-divider" />
        <div className="project-heading">
          {draft ? (
            <input
              aria-label="Nombre del proyecto"
              value={draft.title}
              onChange={(e) =>
                edit((d) => {
                  d.title = e.target.value;
                })
              }
              disabled={!project?.editable}
            />
          ) : (
            <span>Tu estudio de video</span>
          )}
          <span className={`save-state ${saveState}`} aria-live="polite">
            {saveState === "saving" ? (
              <LoaderCircle size={12} className="spin" />
            ) : saveState === "saved" ? (
              <CheckCheck size={13} />
            ) : (
              <span className="status-dot" />
            )}
            {
              (
                {
                  saved: "Guardado en este Mac",
                  dirty: "Cambios pendientes",
                  saving: "Guardando…",
                  conflict: "Revisión en conflicto",
                  invalid: "Revisa los captions",
                  error: "No se pudo guardar",
                } as Record<string, string>
              )[saveState]
            }
          </span>
        </div>
        <div className="top-actions">
          <a className="button subtle" href="/reels/"><Clapperboard size={16} />Reels</a>
          <div className="undo-group">
            <IconButton
              label="Deshacer (⌘Z)"
              onClick={undoEdit}
              disabled={!project?.editable}
            >
              <Undo2 size={17} />
            </IconButton>
            <IconButton
              label="Rehacer (⇧⌘Z)"
              onClick={redoEdit}
              disabled={!redo.length}
            >
              <Redo2 size={17} />
            </IconButton>
            <IconButton
              label="Historial de versiones"
              onClick={() => void openHistory()}
              disabled={!project}
            >
              <History size={17} />
            </IconButton>
          </div>
          <button
            className="button subtle check-button"
            disabled={!project?.editable || activeJob}
            onClick={() => void runJob("check")}
          >
            <ShieldCheck size={16} />
            Comprobar
          </button>
          <button
            className="button primary export-button"
            disabled={!project?.editable || activeJob}
            onClick={() => void runJob("render")}
          >
            <ArrowDownToLine size={16} />
            <span>Exportar video</span>
          </button>
        </div>
      </header>
      {notice && (
        <div className="companion-notice" role="status">
          <span>
            <Check size={14} />
            {notice}
          </span>
          <IconButton label="Cerrar confirmación" onClick={() => setNotice("")}>
            <X size={14} />
          </IconButton>
        </div>
      )}
      {error && (
        <div className="global-alert" role="alert">
          <span>{error}</span>
          <IconButton label="Cerrar aviso" onClick={() => setError("")}>
            <X size={15} />
          </IconButton>
        </div>
      )}
      {conflict && (
        <div className="conflict-banner" role="alert">
          <div>
            <strong>Este proyecto tiene una revisión más reciente.</strong> Tus
            cambios siguen en el editor. Copia los textos antes de cargar la
            versión del disco.
          </div>
          <button
            className="button"
            onClick={() => {
              adoptProject(conflict);
            }}
          >
            Cargar revisión del disco
          </button>
        </div>
      )}
      <div className="workspace">
        <aside className="library">
          <div className="library-heading">
            <span className="eyebrow">TU ESPACIO CREATIVO</span>
            <h1>
              De la idea.
              <br />
              <span>Al movimiento.</span>
            </h1>
            <button
              className="button dark new-button"
              onClick={() => setModal("new")}
            >
              <Plus size={17} />
              Nuevo video <span className="keycap">N</span>
            </button>
          </div>
          <div className="library-section-heading">
            <h2>
              <Layers3 size={14} />
              Estilos
            </h2>
            <span>{styles.length.toString().padStart(2, "0")}</span>
          </div>
          <div className="styles-list">
            {styles.map((style, i) => (
              <button
                key={style.id}
                className={`style-card ${draft?.styleId === style.id ? "selected" : ""}`}
                onClick={() =>
                  edit((d) => {
                    d.styleId = style.id;
                  })
                }
                disabled={!project?.editable}
                aria-pressed={draft?.styleId === style.id}
              >
                <div className={`style-image style-${i}`}>
                  <video
                    muted
                    playsInline
                    loop
                    poster={style.posterUrl}
                    src={style.previewUrl}
                    onMouseEnter={(e) =>
                      void e.currentTarget.play().catch(() => {})
                    }
                    onMouseLeave={(e) => {
                      e.currentTarget.pause();
                      e.currentTarget.currentTime = 0;
                    }}
                  />
                  <span className="style-number">0{i + 1}</span>
                  {draft?.styleId === style.id && (
                    <span className="selected-badge">
                      <Check size={12} />
                    </span>
                  )}
                </div>
                <div className="style-label">
                  <strong>{style.name}</strong>
                  <span>{style.description}</span>
                </div>
              </button>
            ))}
          </div>
          <div className="library-section-heading projects-heading">
            <h2>
              <FileVideo size={14} />
              Proyectos
            </h2>
            <span>{projects.length.toString().padStart(2, "0")}</span>
          </div>
          <div className="projects-list">
            {projects.map((p) => (
              <button
                key={p.id}
                className={`project-row ${project?.id === p.id ? "active" : ""}`}
                title={p.id}
                onClick={() => void openProject(p.id)}
              >
                <span className="project-thumbnail">
                  {p.thumbnailUrl ? (
                    <img src={p.thumbnailUrl} alt="" />
                  ) : (
                    <Clapperboard size={16} />
                  )}
                </span>
                <span>
                  <strong>{p.title || p.id}</strong>
                  <small>{p.id}</small>
                  <span
                    className={`project-export-state ${p.mediaUrl || p.lastExport?.mediaUrl ? (p.lastExport?.revision && p.lastExport.revision === p.revision && !(project?.id === p.id && dirty) ? "current" : "stale") : "none"}`}
                  >
                    <span className="status-dot" />
                    {p.mediaUrl || p.lastExport?.mediaUrl
                      ? p.lastExport?.revision &&
                        p.lastExport.revision === p.revision &&
                        !(project?.id === p.id && dirty)
                        ? "MP4 actualizado"
                        : p.editable
                          ? "MP4 anterior"
                          : "MP4 original"
                      : "Sin exportar"}
                  </span>
                </span>
                {project?.id === p.id && (
                  <span className="active-project-dot" />
                )}
              </button>
            ))}
          </div>
          <button
            className="library-settings"
            onClick={() => void openSettings()}
          >
            <span className="local-icon">
              <span />
            </span>
            <span>
              Estudio local<small>Archivos en tu Mac</small>
            </span>
            <Settings2 size={16} />
          </button>
        </aside>
        <main className="editor-main">
          <div className="canvas-toolbar">
            <div>
              <span className="eyebrow">LIENZO</span>
              <span className="canvas-divider">/</span>
              <span>
                {activeStyle?.name ||
                  (project?.styleId ? project.styleId : "Composición original")}
              </span>
              {previewBusy && <LoaderCircle size={12} className="spin" />}
              {project?.lastExport?.mediaUrl && (
                <a
                  className="export-status"
                  href={project.lastExport.mediaUrl}
                  target="_blank"
                  rel="noreferrer"
                >
                  {project.lastExport.revision === project.revision && !dirty
                    ? "MP4 actualizado"
                    : "MP4 anterior"}{" "}
                  <ArrowRight size={10} />
                </a>
              )}
            </div>
            <span className="format-tag">
              9:16 <span>·</span> 1080 × 1920
            </span>
          </div>
          {layoutIssues.length > 0 && (
            <div className="layout-warning" role="status">
              <strong>Revisa el encuadre</strong>
              {layoutIssues.slice(0, 3).map((issue, i) => (
                <span key={i}>{issue.message}</span>
              ))}
              {layoutIssues.length > 3 && (
                <span>
                  Y {layoutIssues.length - 3} avisos más en este frame.
                </span>
              )}
            </div>
          )}
          <div className="preview-stage" ref={stage}>
            {loading ? (
              <div className="empty-state">
                <LoaderCircle className="spin" />
                <p>Abriendo tu proyecto…</p>
              </div>
            ) : !project ? (
              <div className="empty-state">
                <Clapperboard size={36} />
                <h2>Tu próxima historia empieza aquí.</h2>
                <button
                  className="button primary"
                  onClick={() => setModal("new")}
                >
                  Crear un video
                </button>
              </div>
            ) : (
              <>
                <div className="canvas-side-label">
                  {String(sceneIndex + 1).padStart(2, "0")} /{" "}
                  {String(scenes.length).padStart(2, "0")}
                  <span>
                    {scene ? kindLabel[scene.kind] || "ESCENA" : "VIDEO"}
                  </span>
                </div>
                <div
                  className="preview-frame"
                  style={
                    project.editable
                      ? {
                          width: 1080 * previewScale,
                          height: 1920 * previewScale,
                        }
                      : undefined
                  }
                >
                  {project.editable ? (
                    <iframe
                      ref={iframe}
                      title="Vista previa del video"
                      srcDoc={previewHtml || undefined}
                      src={
                        previewHtml
                          ? undefined
                          : `/api/projects/${project.id}/preview`
                      }
                      style={{
                        width: 1080,
                        height: 1920,
                        transform: `scale(${previewScale})`,
                      }}
                      onLoad={() =>
                        iframe.current?.contentWindow?.postMessage(
                          { type: "studio:seek", time: timeRef.current },
                          "*",
                        )
                      }
                    />
                  ) : project.mediaUrl ? (
                    <video
                      controls
                      src={project.mediaUrl}
                      poster={project.thumbnailUrl}
                    />
                  ) : (
                    <div className="empty-state">
                      <FileVideo />
                      <p>Este proyecto no tiene MP4 disponible.</p>
                    </div>
                  )}
                </div>
                <div className="canvas-note">
                  <span className="status-dot" />
                  {dirty
                    ? "Vista previa con cambios"
                    : "Vista previa del proyecto"}
                  <span>MP4 al exportar</span>
                </div>
              </>
            )}
          </div>
          <div className="transport">
            <div className="playback-buttons">
              <IconButton
                label="Escena anterior"
                disabled={!scenes.length}
                onClick={() => {
                  const i = Math.max(0, sceneIndex - 1);
                  selectScene(i);
                }}
              >
                <ArrowLeft size={15} />
              </IconButton>
              <button
                className="play-button"
                disabled={!scenes.length}
                aria-label={playing ? "Pausar" : "Reproducir"}
                onClick={() => {
                  if (time >= duration) seek(0);
                  syncAudio(timeRef.current, !playing);
                  setPlaying((p) => !p);
                }}
              >
                {playing ? (
                  <Pause size={17} fill="currentColor" />
                ) : (
                  <Play size={17} fill="currentColor" />
                )}
              </button>
              <IconButton
                label="Escena siguiente"
                disabled={!scenes.length}
                onClick={() => {
                  const i = Math.min(scenes.length - 1, sceneIndex + 1);
                  selectScene(i);
                }}
              >
                <ArrowRight size={15} />
              </IconButton>
            </div>
            <span className="timecode">
              {fmt(time)}
              <span> / {fmt(duration)}</span>
            </span>
            <input
              className="scrubber"
              aria-label="Posición de reproducción"
              type="range"
              min="0"
              max={duration || 1}
              step="0.01"
              value={time}
              onChange={(e) => seek(Number(e.target.value), true)}
              style={
                {
                  "--played": `${(time / (duration || 1)) * 100}%`,
                } as React.CSSProperties
              }
            />
            <IconButton
              label={muted ? "Activar sonido" : "Silenciar"}
              onClick={() => setMuted((m) => !m)}
            >
              <Volume2 size={17} opacity={muted ? 0.35 : 1} />
            </IconButton>
            <span className="shortcut-hint">espacio</span>
          </div>
          <section className="scene-section" aria-label="Escenas">
            <div className="scene-section-title">
              <h2>
                La secuencia <span>{scenes.length} escenas</span>
              </h2>
              <span>
                <Clock3 size={12} />
                {duration.toFixed(1)} s
              </span>
            </div>
            <div className="scene-strip">
              {scenes.map((s, i) => (
                <button
                  key={i}
                  className={`scene-card ${i === sceneIndex ? "active" : ""}`}
                  onClick={() => selectScene(i)}
                >
                  <div className={`scene-art kind-${s.kind}`}>
                    <span className="scene-index">
                      {String(i + 1).padStart(2, "0")}
                    </span>
                    <span className="scene-art-title">
                      {s.kind === "outro" ? (
                        <>
                          IA
                          <br />
                          AL DÍA<span className="scene-art-dot">.</span>
                        </>
                      ) : (
                        (s.titleLines || [s.headline || labelScene(s, i)]).map(
                          (line, j) => (
                            <React.Fragment key={j}>
                              {line}
                              <br />
                            </React.Fragment>
                          ),
                        )
                      )}
                    </span>
                    {s.hero && <span className="scene-art-hero">{s.hero}</span>}
                    <span className="scene-length">
                      {Number(s.duration).toFixed(1)} s
                    </span>
                  </div>
                  <div className="scene-caption">
                    <strong>{kindLabel[s.kind] || `ESCENA ${i + 1}`}</strong>
                    {s.voiceDirty && (
                      <span
                        title="Voz pendiente de regenerar"
                        className="voice-dot"
                      />
                    )}
                  </div>
                </button>
              ))}
            </div>
          </section>
          {job && (
            <div className={`job-panel ${job.status}`}>
              <button
                className="job-summary"
                onClick={() => setShowLogs((v) => !v)}
              >
                <span>
                  {activeJob ? (
                    <LoaderCircle size={15} className="spin" />
                  ) : job.status === "succeeded" ? (
                    <Check size={15} />
                  ) : (
                    <CircleHelp size={15} />
                  )}
                  <strong>
                    {(
                      {
                        check: "Comprobación",
                        render: "Exportación",
                        snapshot: "Capturas",
                        voice: "Generación de voz",
                      } as Record<string, string>
                    )[job.type] || job.type}
                  </strong>
                  <span>
                    {
                      (
                        {
                          queued: "En cola",
                          running: "En curso",
                          succeeded: "Completada",
                          failed: "Error",
                          cancelled: "Detenida",
                        } as Record<string, string>
                      )[job.status]
                    }
                  </span>
                </span>
                <span>
                  {activeJob ? `${Math.round(job.progress || 0)} %` : ""}
                  <ChevronDown size={14} />
                </span>
              </button>
              {activeJob && (
                <div className="job-progress">
                  <span style={{ width: `${job.progress || 0}%` }} />
                </div>
              )}
              {showLogs && (
                <div className="job-details">
                  <pre>
                    {(job.logs || []).slice(-30).join("\n") ||
                      "Esperando salida del proceso…"}
                    {job.error ? `\n${job.error}` : ""}
                  </pre>
                  <div className="job-actions">
                    {activeJob && (
                      <button
                        className="button small"
                        onClick={() =>
                          api(`/api/jobs/${job.id}/cancel`, post({}))
                            .then(setJob)
                            .catch((e) => setError(e.message))
                        }
                      >
                        <Square size={12} />
                        Detener
                      </button>
                    )}
                    {job.status === "succeeded" && job.result?.mediaUrl && (
                      <a
                        className="button primary small"
                        download
                        href={job.result.mediaUrl}
                      >
                        <ArrowDownToLine size={13} />
                        Descargar MP4
                      </a>
                    )}
                    {job.status === "succeeded" && job.type === "check" && (
                      <button
                        className="button small"
                        onClick={() => void runJob("snapshot")}
                      >
                        Generar capturas
                      </button>
                    )}
                    {job.result?.snapshots?.map((s: any, i: number) => (
                      <a
                        key={i}
                        href={typeof s === "string" ? s : s.url}
                        target="_blank"
                        rel="noreferrer"
                      >
                        Captura {i + 1}
                      </a>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </main>
        <aside className="inspector">
          <div className="inspector-tabs">
            <button
              className={tab === "edit" ? "active" : ""}
              onClick={() => setTab("edit")}
            >
              <Settings2 size={15} />
              Editar
            </button>
            <button
              className={tab === "chat" ? "active" : ""}
              onClick={() => setTab("chat")}
            >
              <Sparkles size={15} />
              Este chat
            </button>
          </div>
          {tab === "edit" ? (
            <>
              {!project?.editable ? (
                <div className="inspector-content">
                  <span className="eyebrow">ARCHIVO ORIGINAL</span>
                  <h2>Un video, tal como fue creado.</h2>
                  <p className="muted">
                    Este proyecto no tiene un episodio estructurado. Puedes
                    reproducir su exportación y crear un proyecto nuevo para
                    editar textos, voz y captions.
                  </p>
                  {project?.mediaUrl && (
                    <a href={project.mediaUrl} className="button" download>
                      Descargar MP4
                    </a>
                  )}
                </div>
              ) : (
                <>
                  <div className="inspector-heading">
                    <div>
                      <span className="eyebrow">
                        ESCENA {String(sceneIndex + 1).padStart(2, "0")}
                      </span>
                      <h2>
                        {scene
                          ? kindLabel[scene.kind]?.toLocaleLowerCase("es") ||
                            "Contenido"
                          : "Contenido"}
                      </h2>
                    </div>
                    <label className="duration-field">
                      <input
                        aria-label="Duración de la escena en segundos"
                        type="number"
                        min="0.2"
                        step="0.1"
                        value={scene?.duration || ""}
                        onChange={(e) => {
                          const next = Number(e.target.value);
                          if (next > 0)
                            edit((d) => {
                              if (!d.episode) return;
                              const delta =
                                next - d.episode.scenes[sceneIndex].duration;
                              const start = starts[sceneIndex],
                                oldEnd =
                                  start + d.episode.scenes[sceneIndex].duration;
                              d.episode.scenes[sceneIndex].duration = next;
                              delete d.episode.audioMaster;
                              d.captions = d.captions.map((c) =>
                                c.start >= oldEnd
                                  ? {
                                      ...c,
                                      start: c.start + delta,
                                      end: c.end + delta,
                                    }
                                  : c.start >= start
                                    ? {
                                        ...c,
                                        start:
                                          start +
                                          ((c.start - start) * next) /
                                            (oldEnd - start),
                                        end:
                                          start +
                                          ((c.end - start) * next) /
                                            (oldEnd - start),
                                      }
                                    : c,
                              );
                            });
                        }}
                      />
                      <span>s</span>
                    </label>
                  </div>
                  <div className="edit-tabs">
                    <button
                      className={editTab === "text" ? "active" : ""}
                      onClick={() => setEditTab("text")}
                    >
                      Texto
                    </button>
                    <button
                      className={editTab === "captions" ? "active" : ""}
                      onClick={() => setEditTab("captions")}
                    >
                      Captions <span>{draft?.captions.length}</span>
                    </button>
                    <button
                      className={editTab === "voice" ? "active" : ""}
                      onClick={() => setEditTab("voice")}
                    >
                      Voz
                    </button>
                  </div>
                  <div className="inspector-scroll">
                    {scene && editTab === "text" && (
                      <div className="text-editor">
                        <div className="field-group">
                          <span className="eyebrow">LO QUE SE VE</span>
                          <label>
                            Titular
                            <textarea
                              rows={3}
                              value={
                                scene.titleLines?.join("\n") ||
                                scene.headline ||
                                ""
                              }
                              onChange={(e) =>
                                scene.titleLines
                                  ? editScene(
                                      "titleLines",
                                      e.target.value.split("\n"),
                                    )
                                  : editScene("headline", e.target.value)
                              }
                              placeholder="Escribe el titular"
                            />
                          </label>
                          <span className="field-help">
                            Un salto de línea marca cada línea del titular.
                          </span>
                          <div className="scale-field">
                            <label htmlFor="headline-scale">
                              Tamaño del titular
                            </label>
                            <output>
                              {Math.round(
                                (scene.design?.headlineScale || 1) * 100,
                              )}{" "}
                              %
                            </output>
                            <input
                              id="headline-scale"
                              type="range"
                              min="0.7"
                              max="1.4"
                              step="0.05"
                              value={scene.design?.headlineScale || 1}
                              onChange={(e) =>
                                edit((d) => {
                                  if (d.episode) {
                                    const s = d.episode.scenes[sceneIndex];
                                    s.design = {
                                      ...s.design,
                                      headlineScale: Number(e.target.value),
                                    };
                                  }
                                })
                              }
                            />
                          </div>
                        </div>
                        {(scene.kind === "intro"
                          ? ["deck"]
                          : scene.kind === "diagram"
                            ? [
                                "nodeA",
                                "nodeB",
                                "connector",
                                "secondLabel",
                                "secondLines",
                                "detail",
                                "source",
                                "sourceDate",
                              ]
                            : scene.kind === "outro"
                              ? ["detail", "source"]
                              : [
                                  "hero",
                                  "heroLabel",
                                  "secondLabel",
                                  "secondLines",
                                  "detail",
                                  "source",
                                  "sourceDate",
                                ]
                        ).map((key) => (
                          <label key={key}>
                            {
                              (
                                {
                                  deck: "Descripción de apertura",
                                  nodeA: "Nodo de origen",
                                  nodeB: "Nodo de destino",
                                  connector: "Conexión entre nodos",
                                  hero: "Dato principal",
                                  heroLabel: "Descripción del dato",
                                  secondLabel: "Etiqueta secundaria",
                                  secondLines: "Texto secundario",
                                  detail: "Detalle",
                                  source: "Fuente",
                                  sourceDate: "Fecha de la fuente",
                                } as Record<string, string>
                              )[key]
                            }
                            {key === "secondLines" ||
                            key === "detail" ||
                            key === "deck" ||
                            key === "connector" ? (
                              <textarea
                                rows={2}
                                value={
                                  Array.isArray(scene[key])
                                    ? scene[key].join("\n")
                                    : scene[key] || ""
                                }
                                placeholder="Añadir texto…"
                                onChange={(e) =>
                                  editScene(
                                    key,
                                    key === "secondLines"
                                      ? e.target.value.split("\n")
                                      : e.target.value,
                                  )
                                }
                              />
                            ) : (
                              <input
                                value={scene[key] || ""}
                                placeholder={
                                  key === "source"
                                    ? "Nombre de la fuente"
                                    : "Añadir texto…"
                                }
                                onChange={(e) => editScene(key, e.target.value)}
                              />
                            )}
                          </label>
                        ))}
                        <div className="editor-tip">
                          <span>
                            <Layers3 size={15} />
                          </span>
                          <p>
                            El estilo cambia la forma.
                            <br />
                            Tu historia conserva su contenido.
                          </p>
                        </div>
                      </div>
                    )}
                    {editTab === "captions" && (
                      <div className="captions-editor">
                        <div className="caption-toolbar">
                          <p>
                            Sincroniza cada palabra.
                            <span>
                              Haz clic en un fragmento para escucharlo.
                            </span>
                          </p>
                          <IconButton
                            label="Añadir caption"
                            onClick={() =>
                              edit((d) => {
                                const start = Math.min(
                                  time,
                                  Math.max(0, duration - 0.5),
                                );
                                d.captions.push({
                                  start,
                                  end: Math.min(duration, start + 2),
                                  text: "",
                                });
                                d.captions.sort((a, b) => a.start - b.start);
                              })
                            }
                          >
                            <Plus size={17} />
                          </IconButton>
                        </div>
                        {captionErrors.length > 0 && (
                          <div className="validation-errors" role="alert">
                            {captionErrors.map((e) => (
                              <p key={e}>{e}</p>
                            ))}
                          </div>
                        )}
                        {draft?.captions.map((c, i) => (
                          <div
                            key={i}
                            className={`caption-row ${captionIndex === i ? "selected" : ""}`}
                            onClick={() => {
                              setCaptionIndex(i);
                              seek(c.start, true);
                            }}
                          >
                            <div className="caption-row-heading">
                              <span>{String(i + 1).padStart(2, "0")}</span>
                              <div className="caption-times">
                                <input
                                  aria-label={`Inicio del caption ${i + 1}`}
                                  type="number"
                                  step="0.01"
                                  value={Number(c.start.toFixed(3))}
                                  onChange={(e) =>
                                    edit((d) => {
                                      d.captions[i].start = Number(
                                        e.target.value,
                                      );
                                    })
                                  }
                                />
                                <span>→</span>
                                <input
                                  aria-label={`Fin del caption ${i + 1}`}
                                  type="number"
                                  step="0.01"
                                  value={Number(c.end.toFixed(3))}
                                  onChange={(e) =>
                                    edit((d) => {
                                      d.captions[i].end = Number(
                                        e.target.value,
                                      );
                                    })
                                  }
                                />
                              </div>
                            </div>
                            <textarea
                              aria-label={`Texto del caption ${i + 1}`}
                              rows={2}
                              value={c.text}
                              onChange={(e) =>
                                edit((d) => {
                                  d.captions[i].text = e.target.value;
                                })
                              }
                            />
                            <div className="caption-actions">
                              <button
                                onClick={(e) => {
                                  e.stopPropagation();
                                  edit((d) => {
                                    const item = d.captions[i],
                                      words = item.text.split(/\s+/),
                                      half = Math.ceil(words.length / 2),
                                      middle = (item.start + item.end) / 2;
                                    d.captions.splice(
                                      i,
                                      1,
                                      {
                                        ...item,
                                        text: words.slice(0, half).join(" "),
                                        end: middle,
                                      },
                                      {
                                        ...item,
                                        text: words.slice(half).join(" "),
                                        start: middle,
                                      },
                                    );
                                  });
                                }}
                              >
                                <Scissors size={12} />
                                Dividir
                              </button>
                              <button
                                aria-label={`Eliminar caption ${i + 1}`}
                                onClick={(e) => {
                                  e.stopPropagation();
                                  edit((d) => {
                                    d.captions.splice(i, 1);
                                  });
                                }}
                              >
                                <Trash2 size={12} />
                              </button>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                    {scene && editTab === "voice" && (
                      <div className="voice-editor">
                        <span className="eyebrow">LO QUE SE ESCUCHA</span>
                        <label>
                          Narración
                          <textarea
                            rows={7}
                            value={scene.narration || ""}
                            onChange={(e) =>
                              edit((d) => {
                                if (d.episode) {
                                  d.episode.scenes[sceneIndex].narration =
                                    e.target.value;
                                  d.episode.scenes[sceneIndex].voiceDirty =
                                    true;
                                }
                              })
                            }
                          />
                        </label>
                        {scene.voiceDirty ? (
                          <div className="voice-warning">
                            <AudioLines size={17} />
                            <div>
                              <strong>La voz necesita actualizarse.</strong>
                              <p>
                                La toma actual corresponde a la narración
                                anterior.
                              </p>
                            </div>
                          </div>
                        ) : (
                          <div className="voice-ready">
                            <Check size={15} />
                            Toma disponible
                            {scene.voiceDuration
                              ? ` · ${scene.voiceDuration.toFixed(2)} s`
                              : ""}
                          </div>
                        )}
                        {scene.voiceDuration &&
                          scene.voiceDuration + Number(scene.audioOffset || 0) >
                            scene.duration && (
                            <div className="validation-errors">
                              La voz excede la duración de la escena.
                            </div>
                          )}
                        {scene.audio && (
                          <audio
                            className="scene-audio"
                            controls
                            onPlay={() => setPlaying(false)}
                            src={`/files/videos/${project?.id}/${scene.audio}`}
                          />
                        )}
                        <div className="voice-detail">
                          <span>Voz del episodio</span>
                          <strong>
                            {draft?.episode?.voice?.name || "Voz del proyecto"}
                          </strong>
                          <span>
                            {draft?.episode?.voice?.direction || "Voz original"}
                          </span>
                        </div>
                        <button
                          className="button dark"
                          disabled={voiceRequestBusy}
                          onClick={() => void requestVoice()}
                        >
                          {voiceRequestBusy ? (
                            <LoaderCircle size={16} className="spin" />
                          ) : (
                            <AudioLines size={16} />
                          )}
                          Pedir voz en este chat
                        </button>
                        <label className="button upload-button">
                          <Upload size={15} />
                          Reemplazar archivo
                          <input
                            type="file"
                            accept="audio/*"
                            onChange={(e) => {
                              if (e.target.files?.[0])
                                void uploadAudio(e.target.files[0]);
                            }}
                          />
                        </label>
                        <button
                          className="text-button"
                          onClick={() => void openSettings()}
                        >
                          Voz desde este chat <ArrowRight size={13} />
                        </button>
                      </div>
                    )}
                  </div>
                  <div className="inspector-footer">
                    <span className="status-dot" />
                    Edición reversible · guardado automático
                  </div>
                </>
              )}
            </>
          ) : (
            <div className="chat-panel companion-panel">
              <div className="chat-intro">
                <span className="codex-avatar">
                  <MessageSquare size={18} />
                </span>
                <div>
                  <strong>Feedback para este chat.</strong>
                  <p>El editor acompaña tu conversación.</p>
                </div>
                <IconButton
                  label="Ver vínculo con este chat"
                  onClick={() => void openSettings()}
                >
                  <Settings2 size={15} />
                </IconButton>
              </div>
              <div className="companion-explanation">
                <span
                  className={`connection-status ${companion?.connected ? "ready" : ""}`}
                >
                  <span className="status-dot" />
                  {!companion
                    ? "Consultando vínculo…"
                    : companion.connected
                      ? "Vinculado a este chat"
                      : "Vínculo no disponible"}
                </span>
                <p>
                  Tu feedback aparece en la conversación de Codex que acompaña a
                  este editor. Las respuestas se leen allí.
                </p>
                {companion?.error && (
                  <p className="companion-error">{companion.error}</p>
                )}
              </div>
              <div className="chat-messages">
                {!chat.messages.length && (
                  <div className="chat-empty">
                    <span className="eyebrow">COMPARTE LO QUE VES</span>
                    <h3>
                      La idea sigue
                      <br />
                      en este chat.
                    </h3>
                    <p>
                      Envía un ajuste con la escena y el segundo seleccionados.
                      Los cambios en los archivos se reflejan en el editor.
                    </p>
                    {[
                      "Haz este titular más grande",
                      "Revisa el ritmo de esta escena",
                      "Comprueba que los captions encajan",
                    ].map((text) => (
                      <button key={text} onClick={() => setMessage(text)}>
                        {text}
                        <ArrowRight size={13} />
                      </button>
                    ))}
                  </div>
                )}
                {chat.messages.map((m) => (
                  <div
                    key={m.id}
                    className="chat-message user companion-request"
                  >
                    <div className="message-author">
                      <MessageSquare size={11} />
                      {(
                        {
                          sent: "Feedback enviado a este chat",
                          completed: "Atendida en este chat",
                          failed: "No se pudo completar",
                          sending: "Enviando a este chat…",
                        } as Record<string, string>
                      )[m.status || ""] || "Solicitud del editor"}
                    </div>
                    <div className="message-content">
                      {m.content || m.message || ""}
                    </div>
                    {m.note && <p className="field-help">{m.note}</p>}
                    {m.status === "sent" && m.notice && (
                      <p className="field-help">{m.notice}</p>
                    )}
                    {m.error && (
                      <p className="validation-errors" role="status">
                        {m.error}
                      </p>
                    )}
                    {m.context && (
                      <span className="message-context">
                        Escena {Number(m.context.sceneIndex ?? 0) + 1} ·{" "}
                        {fmt(m.context.time || 0)}
                      </span>
                    )}
                  </div>
                ))}
                <div ref={chatEnd} />
              </div>
              <div className="chat-compose">
                <span className="context-chip">
                  <span className="status-dot" />
                  Escena {String(sceneIndex + 1).padStart(2, "0")}
                  <span>·</span>
                  {fmt(time)}
                  {captionIndex !== null && (
                    <span>· Caption {captionIndex + 1}</span>
                  )}
                </span>
                <textarea
                  aria-label="Feedback para este chat"
                  placeholder="¿Qué cambiamos en esta escena?"
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" && !e.shiftKey) {
                      e.preventDefault();
                      void sendChat();
                    }
                  }}
                />
                <div>
                  <span>
                    ↵ enviar <span>· ⇧↵ nueva línea</span>
                  </span>
                  <button
                    className="send-button"
                    aria-label="Enviar feedback a este chat"
                    disabled={!message.trim() || chatBusy || !project}
                    onClick={() => void sendChat()}
                  >
                    {chatBusy ? (
                      <LoaderCircle size={16} className="spin" />
                    ) : (
                      <ArrowRight size={19} />
                    )}
                  </button>
                </div>
              </div>
              <p className="chat-disclaimer">
                Las respuestas y aprobaciones se leen en Codex.
              </p>
            </div>
          )}
        </aside>
      </div>
      <audio ref={audio} preload="auto" />
      {modal === "new" && (
        <Modal
          title="Dale movimiento a una idea."
          eyebrow="NUEVO VIDEO"
          onClose={() => setModal(null)}
          wide
        >
          <form onSubmit={createProject} className="new-project-form">
            <div className="new-form-main">
              <label>
                Nombre del proyecto
                <input
                  required
                  value={newForm.title}
                  onChange={(e) =>
                    setNewForm((v) => ({ ...v, title: e.target.value }))
                  }
                  placeholder="El boletín de hoy…"
                  autoFocus
                />
              </label>
              <label>
                Resumen de Dottie
                <textarea
                  required
                  rows={9}
                  value={newForm.brief}
                  onChange={(e) =>
                    setNewForm((v) => ({ ...v, brief: e.target.value }))
                  }
                  placeholder="Pega aquí las noticias, los datos y las fuentes. Codex los convertirá en un guion que podrás revisar."
                />
              </label>
              <p className="field-help">
                El borrador utiliza solo la información que compartas aquí.
              </p>
            </div>
            <div className="new-form-side">
              <span className="eyebrow">ELIGE SU FORMA</span>
              {styles.map((s) => (
                <button
                  type="button"
                  key={s.id}
                  className={`new-style-option ${newForm.styleId === s.id ? "active" : ""}`}
                  onClick={() => setNewForm((v) => ({ ...v, styleId: s.id }))}
                >
                  <img src={s.posterUrl} alt="" />
                  <strong>{s.name}</strong>
                  <span className="radio-mark">
                    {newForm.styleId === s.id && <Check size={11} />}
                  </span>
                </button>
              ))}
              <label>
                Duración objetivo
                <div className="number-unit">
                  <input
                    type="number"
                    min="5"
                    max="600"
                    step="5"
                    value={newForm.duration}
                    onChange={(e) =>
                      setNewForm((v) => ({
                        ...v,
                        duration: Number(e.target.value),
                      }))
                    }
                  />
                  <span>segundos</span>
                </div>
              </label>
            </div>
            <footer>
              <span>
                <Sparkles size={14} />
                Un borrador para hacer tuyo.
              </span>
              <button
                className="button primary"
                disabled={creating || !newForm.styleId}
              >
                {creating ? (
                  <LoaderCircle size={16} className="spin" />
                ) : (
                  <ArrowRight size={16} />
                )}
                Crear borrador
              </button>
            </footer>
          </form>
        </Modal>
      )}
      {modal === "settings" && (
        <Modal
          title="El editor de este chat."
          eyebrow="MOTION STUDIO · ACOMPAÑANTE"
          onClose={() => setModal(null)}
        >
          <div className="settings-content">
            <div className="connection-card">
              <span className="connection-icon">
                <MessageSquare size={22} />
              </span>
              <div>
                <strong>{companion?.title || "Conversación de Codex"}</strong>
                <p>
                  El feedback se envía a la conversación vinculada. Las
                  respuestas se leen en Codex.
                </p>
                <span
                  className={`connection-status ${companion?.connected ? "ready" : ""}`}
                >
                  <span className="status-dot" />
                  {!companion
                    ? "Consultando vínculo…"
                    : companion.connected
                      ? "Vinculado a este chat"
                      : "Vínculo no disponible"}
                </span>
                {companion?.error && (
                  <p className="companion-error">{companion.error}</p>
                )}
              </div>
            </div>
            <div className="connection-card">
              <span className="connection-icon">
                <AudioLines size={22} />
              </span>
              <div>
                <strong>ElevenLabs del chat</strong>
                <p>
                  No necesita clave aquí. La solicitud de voz se atiende desde
                  esta conversación.
                </p>
                <span className="connection-note">
                  La disponibilidad del conector se comprueba en el chat.
                </span>
              </div>
            </div>
            {draft?.episode?.voice?.id && (
              <div className="voice-detail">
                <span>Voz aprobada del proyecto</span>
                <strong>
                  {draft.episode.voice.name || draft.episode.voice.id}
                </strong>
                <span className="voice-id">{draft.episode.voice.id}</span>
              </div>
            )}
            <button className="button" onClick={() => void refreshCompanion()}>
              <RefreshCw size={14} />
              Comprobar vínculo
            </button>
          </div>
        </Modal>
      )}
      {modal === "history" && (
        <Modal
          title="Cada versión, a mano."
          eyebrow="HISTORIAL DEL PROYECTO"
          onClose={() => setModal(null)}
        >
          <div className="history-content">
            <p className="muted">
              Restaurar crea una nueva revisión. Tus versiones anteriores siguen
              disponibles.
            </p>
            {!history.length && (
              <p className="history-empty">
                Todavía no hay versiones guardadas.
              </p>
            )}
            {history.map((version, i) => (
              <div className="history-row" key={version.id || i}>
                <span className="history-node">
                  <History size={15} />
                </span>
                <div>
                  <strong>
                    {version.title ||
                      version.reason ||
                      `Revisión ${version.revision ?? history.length - i}`}
                  </strong>
                  <small>
                    {version.createdAt || version.updatedAt
                      ? new Date(
                          version.createdAt || version.updatedAt,
                        ).toLocaleString("es", {
                          day: "2-digit",
                          month: "short",
                          hour: "2-digit",
                          minute: "2-digit",
                        })
                      : "Guardada en este Mac"}
                  </small>
                </div>
                <button
                  className="button small"
                  disabled={
                    String(version.revision) === String(project?.revision)
                  }
                  onClick={() => void restoreVersion(version)}
                >
                  {String(version.revision) === String(project?.revision)
                    ? "Actual"
                    : "Restaurar"}
                </button>
              </div>
            ))}
          </div>
        </Modal>
      )}
    </div>
  );
}
const root = createRoot(document.getElementById("root")!);
if (location.pathname.replace(/\/$/, "") === "/reels") {
  document.title = "Reels del Encuentro · ElFrontend";
  void import("./reels/Reels").then(({ Reels }) => root.render(<Reels />));
} else {
  root.render(<App />);
}
