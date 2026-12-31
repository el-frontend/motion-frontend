import { useEffect, useMemo, useRef, useState } from "react";
import {
  ArrowUpRight,
  ArrowUpDown,
  Bookmark,
  Captions,
  Check,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  CircleHelp,
  Clock3,
  Copy,
  Crop,
  Download,
  Film,
  Filter,
  GalleryHorizontalEnd,
  ListVideo,
  LoaderCircle,
  MessageSquare,
  Play,
  RotateCcw,
  Search,
  X,
} from "lucide-react";
import "./reels.css";

type Script = {
  id: string;
  lote?: number;
  slug: string;
  fps: number;
  duracion: number;
  ponente: string;
  encuadre: string;
  descripcion: string;
  cortes: { entrada: number; salida: number }[];
  fotogramas: { reel: number; descripcion: string }[];
  escenas: {
    desde: number;
    hasta: number;
    nombre: string;
    voz: string;
    pantalla: string;
    visual: string;
  }[];
};
const scripts = new Map(
  Object.values(
    import.meta.glob<Script>("../../reels/guiones/EDC-*.json", { eager: true, import: "default" }),
  ).map((script) => [script.id, script]),
);
const reviewingScripts = () => new URLSearchParams(location.search).get("guiones") === "1";
const scriptTab = 4;
const batchOf = (script: Script) => script.lote ?? 1;
const batches = [...new Set(Array.from(scripts.values(), batchOf))].sort((a, b) => b - a);
function selectedBatch() {
  const batch = Number(new URLSearchParams(location.search).get("lote"));
  const script = scripts.get(location.hash.slice(1));
  return reviewingScripts() && batches.includes(batch) && (!script || batchOf(script) === batch)
    ? batch
    : 0;
}

type Frame = { x: number; y: number; alto: number; segundo: number };
type Review = { favorito: boolean; nota: string; recorte: Frame | null; revision: number };
type Moment = {
  id: string;
  tema: string;
  titulo: string;
  descripcion: string;
  edicion: string;
  busqueda: string;
  nota: number[];
  desde: number;
  hasta: number;
  inicio: string;
  fin: string;
  inicioSeg: number;
  finSeg: number;
  review: Review;
  subtitulos: { tiempo: string; texto: string }[];
};

const dimensions = [
  ["Gancho", 3, "La primera frase plantea una pregunta, una sorpresa o un conflicto."],
  ["Valor", 3, "Aporta una experiencia concreta, una explicación o una historia con remate."],
  ["Claridad", 2, "El fragmento se entiende fuera del directo y tiene un cierre propio."],
  ["Conversación", 2, "Invita a compartir una experiencia, discrepar o enviárselo a alguien."],
] as const;
const score = (m: Moment) => dimensions.reduce((sum, [, weight], i) => sum + m.nota[i] * weight, 0);
const annotated = (m: Moment) => Boolean(m.review.nota.trim() || m.review.recorte);
const duration = (m: Moment, scripted: boolean) => {
  const script = scripted && scripts.get(m.id);
  return script ? script.duracion / script.fps : m.finSeg - m.inicioSeg;
};
const durationLabel = (m: Moment, scripted: boolean) => {
  const length = Math.round(duration(m, scripted));
  return Math.floor(length / 60) + ":" + String(length % 60).padStart(2, "0");
};
const interval = (m: Moment) => m.inicio.slice(0, 8) + " – " + m.fin.slice(0, 8);
const poster = (m: Moment) => "/api/reels/" + m.id + "/vista.jpg";
const normalize = (s: string) => s.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
const frameWidth = 81 / 256;
const clamp = (n: number, max: number) => Math.min(Math.max(0, n), max);

function exportCSV(moments: Moment[]) {
  const header = [
    "ID",
    "Tema",
    "Título",
    "Inicio",
    "Fin",
    "Puntuación",
    ...dimensions.map((d) => d[0]),
    "Descripción",
    "Edición",
    "Consulta",
    "Favorito",
    "Notas",
    "Encuadre 9:16",
    "Desde SRT",
    "Hasta SRT",
  ];
  const rows = moments.map((m) => [
    m.id,
    m.tema,
    m.titulo,
    m.inicio,
    m.fin,
    score(m),
    ...m.nota,
    scripts.get(m.id)?.descripcion ?? m.descripcion,
    m.edicion,
    m.busqueda,
    m.review.favorito ? "Sí" : "No",
    m.review.nota,
    m.review.recorte ? JSON.stringify(m.review.recorte) : "",
    m.desde,
    m.hasta,
  ]);
  function cell(value: string | number) {
    const text = String(value).replace(/^(\s*[=+@-])/, "'$1");
    return '"' + text.replaceAll('"', '""') + '"';
  }
  const csv = [header, ...rows].map((row) => row.map(cell).join(",")).join("\r\n");
  const url = URL.createObjectURL(new Blob(["\uFEFF", csv], { type: "text/csv;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = "reels-encuentro-2026.csv";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function Guide({ close }: { close: () => void }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    ref.current?.showModal();
  }, []);
  return (
    <dialog className="guide" ref={ref} onClose={close}>
      <button className="icon close-guide" aria-label="Cerrar" onClick={close}>
        <X />
      </button>
      <h2>Cómo puntuamos los reels</h2>
      <p>
        Cada corte recibe cuatro notas de 1 a 10. La suma ponderada da hasta 100 puntos de prioridad
        editorial.
      </p>
      {dimensions.map(([name, weight, detail]) => (
        <section key={name}>
          <b>
            {name} · {weight * 10} %
          </b>
          <p>{detail}</p>
        </section>
      ))}
      <p>
        La selección considera la importancia del inicio en{" "}
        <a
          href="https://blog.youtube/creator-and-artist-stories/youtube-shorts-deep-dive/"
          target="_blank"
          rel="noreferrer"
        >
          YouTube Shorts
        </a>{" "}
        y los debates sobre confianza en la IA de la{" "}
        <a href="https://survey.stackoverflow.co/2025/ai" target="_blank" rel="noreferrer">
          encuesta de Stack Overflow
        </a>
        .
      </p>
      <p>
        La nota es una estimación editorial. La viralidad queda por medir. Cada ficha permite
        contrastar su tema en{" "}
        <a
          href="https://support.google.com/trends/answer/4365533?hl=es"
          target="_blank"
          rel="noreferrer"
        >
          Google Trends
        </a>
        . El interés relativo de búsqueda queda fuera del cálculo.
      </p>
    </dialog>
  );
}

function Favorite({ moment, toggle, busy }: { moment: Moment; toggle: () => void; busy: boolean }) {
  const active = moment.review.favorito;
  const action = active ? "Quitar de guardados" : "Guardar reel";
  return (
    <button
      type="button"
      className="icon fav"
      disabled={busy}
      title={action}
      onClick={toggle}
      aria-pressed={active}
      aria-label={action + " " + moment.id}
    >
      <Bookmark size={19} fill={active ? "currentColor" : "none"} />
    </button>
  );
}

function useLocalFile(path: string, mime = "video/mp4") {
  const [available, setAvailable] = useState("");
  useEffect(() => {
    const controller = new AbortController();
    fetch(path, { method: "HEAD", signal: controller.signal })
      .then((res) => {
        if (
          !controller.signal.aborted &&
          res.ok &&
          res.headers.get("content-type")?.startsWith(mime)
        )
          setAvailable(path);
      })
      .catch(() => {}); // La sala también funciona sin los archivos de producción.
    return () => controller.abort();
  }, [path, mime]);
  return available === path;
}

function BatchDownload({ batch }: { batch: number }) {
  const path = "/files/out/Encuentro-2026-reels-" + String(batch).padStart(2, "0") + ".zip";
  const ready = useLocalFile(path, "application/zip");
  if (!ready) return null;
  const label = "Descargar el lote " + batch + " completo en ZIP";
  return (
    <a className="batch-download" href={path} download aria-label={label} title={label}>
      <Download size={15} /> ZIP
    </a>
  );
}

function Opening({ pauseReview }: { pauseReview: () => void }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const video = useRef<HTMLVideoElement>(null);
  const base = "/files/out/edc-000-entre-amigos";
  const mp4 = base + ".mp4";
  const ready = useLocalFile(mp4);
  if (!ready) return null;
  return (
    <>
      <button
        className="opening-play"
        onClick={() => {
          pauseReview();
          dialog.current?.showModal();
          video.current?.play().catch(() => {});
        }}
      >
        <Play size={16} fill="currentColor" /> Ver apertura <span>1:00</span>
      </button>
      <dialog
        className="opening"
        ref={dialog}
        onClose={() => video.current?.pause()}
        aria-labelledby="opening-title"
      >
        <header>
          <strong id="opening-title">EDC-000 · Entre amigos</strong>
          <button aria-label="Cerrar apertura" onClick={() => dialog.current?.close()}>
            <X size={20} />
          </button>
        </header>
        <video
          ref={video}
          src={mp4}
          poster={base + ".jpg"}
          controls
          playsInline
          preload="none"
          aria-label="Reel de apertura del Encuentro 2026"
        />
        <div className="output-links">
          <a href={mp4} download>
            <Download size={15} /> MP4
          </a>
          <a href="/files/videos/edc-000-entre-amigos/subtitulos.srt" download="EDC-000.srt">
            <Captions size={16} /> SRT
          </a>
          <a href="https://www.youtube.com/watch?v=gjUey4HYkkE" target="_blank" rel="noreferrer">
            Ver encuentro <ArrowUpRight size={14} />
          </a>
        </div>
      </dialog>
    </>
  );
}

function ScriptReview({
  script,
  edit,
  copy,
  copied,
}: {
  script: Script;
  edit: () => void;
  copy: (text: string) => void;
  copied: boolean;
}) {
  const folder = "/files/videos/" + script.slug + "/review/";
  const mp4 = "/files/out/" + script.slug + ".mp4";
  const film = useRef<HTMLVideoElement>(null);
  const voice = useRef<HTMLAudioElement>(null);
  const [videoFailed, setVideoFailed] = useState(false);
  const rendered = useLocalFile(mp4) && !videoFailed;
  const [position, setPosition] = useState(-1);
  const [failed, setFailed] = useState(false);
  const clock = (frame: number, full = false) => {
    const time = new Date(Math.round((frame * 1000) / script.fps)).toISOString();
    return full ? time.slice(11, 23) : time.slice(14, 22);
  };
  const seconds = (script.duracion / script.fps).toLocaleString("es", { maximumFractionDigits: 1 });
  const scene = script.escenas.findIndex((s) => s.desde <= position && position < s.hasta);
  return (
    <section className="sheet script-review">
      <div className="script-meta">
        {script.ponente} · {seconds} s · 9:16
      </div>
      {rendered && (
        <div className="reel-output">
          <video
            ref={film}
            src={mp4}
            poster={"/files/out/" + script.slug + ".jpg"}
            aria-label={"Reel " + script.id}
            controls
            playsInline
            preload="metadata"
            onPlay={() => voice.current?.pause()}
            onTimeUpdate={(e) => setPosition(Math.floor(e.currentTarget.currentTime * script.fps))}
            onError={() => setVideoFailed(true)}
          />
          <div className="output-links">
            <a href={mp4} download>
              <Download size={15} /> MP4
            </a>
            <a
              href={"/files/videos/" + script.slug + "/subtitulos.srt"}
              download={script.id + ".srt"}
            >
              <Captions size={16} /> SRT
            </a>
            <button onClick={() => copy(script.descripcion)}>
              {copied ? <Check size={15} /> : <Copy size={15} />}
              {copied ? "Copiada" : "Copiar descripción"}
            </button>
          </div>
          <div className="scene-jumps" role="group" aria-label="Ir a una escena del reel">
            {script.escenas.map((s, i) => (
              <button
                key={s.desde}
                title={s.nombre}
                aria-label={clock(s.desde) + " · " + s.nombre}
                aria-current={scene === i ? "step" : undefined}
                onClick={() => {
                  voice.current?.pause();
                  const player = film.current!;
                  player.currentTime = s.desde / script.fps;
                  player.play().catch(() => {});
                }}
              >
                {clock(s.desde).slice(0, 5)}
              </button>
            ))}
          </div>
          <h3>Encuadre y bocetos</h3>
        </div>
      )}
      <p>{script.encuadre}</p>
      <div className="sketches">
        {script.fotogramas.map((frame, i) => (
          <a
            key={frame.reel}
            href={folder + "plano-" + (i + 1) + ".jpg"}
            target="_blank"
            rel="noreferrer"
            title={frame.descripcion}
          >
            <img src={folder + "plano-" + (i + 1) + ".jpg"} alt={frame.descripcion} />
            <time>{clock(frame.reel)}</time>
          </a>
        ))}
      </div>
      <div className="script-actions">
        <a href={folder + "referencia.jpg"} target="_blank" rel="noreferrer">
          Ver zona original <ArrowUpRight size={15} />
        </a>
        <button onClick={edit}>
          <Crop size={15} /> Dar indicaciones
        </button>
      </div>
      <h3>{rendered ? "Escuchar solo la voz" : "Audio del corte propuesto"}</h3>
      <audio
        ref={voice}
        src={folder + "corte.m4a"}
        controls
        preload="metadata"
        aria-label={"Audio de " + script.id}
        onPlay={() => film.current?.pause()}
        onTimeUpdate={(e) => setPosition(Math.floor(e.currentTarget.currentTime * script.fps))}
        onError={() => setFailed(true)}
      />
      {failed && (
        <p role="alert">
          Falta el audio de revisión local. La ficha contiene el fragmento original.
        </p>
      )}
      <div className="scene-list">
        {script.escenas.map((s, i) => (
          <button
            key={s.desde}
            aria-current={scene === i ? "step" : undefined}
            disabled={failed}
            onClick={() => {
              film.current?.pause();
              const player = voice.current!;
              player.currentTime = s.desde / script.fps;
              player.play().catch((e) => {
                if (e.name !== "AbortError") setFailed(true);
              });
            }}
          >
            <time>{clock(s.desde)}</time>
            <span>
              <strong>{s.nombre}</strong>
              {s.voz}
              <small className="scene-title">{s.pantalla}</small>
              <small>{s.visual}</small>
            </span>
          </button>
        ))}
      </div>
      <h3>Tramos del original</h3>
      {script.cortes.map((cut) => (
        <div className="code-time" key={cut.entrada}>
          {clock(cut.entrada, true)} – {clock(cut.salida, true)}
        </div>
      ))}
      <h3>Descripción para publicar</h3>
      <p className="publication-copy">{script.descripcion}</p>
      <button className="text-action" onClick={() => copy(script.descripcion)}>
        <Copy size={14} />
        {copied ? "Descripción copiada" : "Copiar descripción"}
      </button>
    </section>
  );
}

type DetailsProps = {
  moment: Moment;
  showScript: boolean;
  previous?: Moment;
  next?: Moment;
  select: (m: Moment) => void;
  busy: boolean;
  save: (m: Moment, review: Review) => Promise<boolean>;
  back: () => void;
  showGuide: () => void;
};

function Details({
  moment: m,
  showScript,
  previous,
  next,
  select,
  back,
  busy,
  save,
  showGuide,
}: DetailsProps) {
  const script = scripts.get(m.id);
  const description = script?.descripcion ?? m.descripcion;
  const video = useRef<HTMLVideoElement>(null);
  const [state, setState] = useState<"idle" | "loading" | "ready" | "failed">("idle");
  const [tab, setTab] = useState(showScript && script ? "Guion" : "Ficha");
  useEffect(() => {
    if (showScript && script) {
      video.current?.pause();
      setTab("Guion");
    }
  }, [showScript, script]);
  const [note, setNote] = useState(m.review.nota);
  const [frame, setFrame] = useState(m.review.recorte);
  const [position, setPosition] = useState(m.review.recorte?.segundo ?? 0);
  const [copied, setCopied] = useState("");
  const edit = tab === "Encuadre 9:16";
  const dirty =
    note !== m.review.nota || JSON.stringify(frame) !== JSON.stringify(m.review.recorte);
  const progress = useRef(m.review.recorte?.segundo ?? 0);
  const time = (offset: number) =>
    new Date((m.inicioSeg + offset) * 1000).toISOString().slice(11, 19);

  useEffect(() => {
    if (!dirty) return;
    const leave = (e: BeforeUnloadEvent) => e.preventDefault();
    window.addEventListener("beforeunload", leave);
    return () => window.removeEventListener("beforeunload", leave);
  }, [dirty]);

  async function copy(text: string) {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(text);
      setTimeout(() => setCopied(""), 1800);
    } catch {
      window.prompt("Copia el texto", text);
    }
  }

  function move(cx: number, cy: number, height: number) {
    const width = height * frameWidth;
    setFrame({
      x: clamp(cx - width / 2, 1 - width),
      y: clamp(cy - height / 2, 1 - height),
      alto: height,
      segundo: video.current?.currentTime ?? 0,
    });
  }

  function play() {
    const player = video.current!;
    setState("loading");
    player.src = "/api/reels/" + m.id + "/clip.mp4";
    player.play().catch((e) => {
      if (e.name !== "AbortError") setState("failed");
    });
  }

  function changeTab(name: string) {
    setTab(name);
    if (name === "Guion") video.current?.pause();
    if (name === "Encuadre 9:16") {
      video.current?.pause();
      if (state === "idle" || state === "failed") {
        setState("loading");
        video.current!.src = "/api/reels/" + m.id + "/clip.mp4";
        video.current!.load();
      }
    }
  }

  return (
    <article className="detail" data-dirty={dirty}>
      <div className="detail-head">
        <button className="icon back" onClick={back} aria-label="Volver a la lista">
          <ChevronLeft />
        </button>
        <button className="id copy-id" onClick={() => copy(m.id)} title="Copiar ID">
          {m.id}
          {copied === m.id ? <Check size={13} /> : <Copy size={13} />}
        </button>
        <span className="code-time">{interval(m)}</span>
        <div className="nav-arrows">
          <Favorite
            moment={m}
            busy={busy}
            toggle={() => void save(m, { ...m.review, favorito: !m.review.favorito })}
          />
          <button
            className="icon"
            disabled={!previous}
            onClick={() => previous && select(previous)}
            aria-label="Anterior"
          >
            <ChevronLeft size={19} />
          </button>
          <button
            className="icon"
            disabled={!next}
            onClick={() => next && select(next)}
            aria-label="Siguiente"
          >
            <ChevronRight size={19} />
          </button>
        </div>
      </div>
      <div className="player" hidden={tab === "Guion"}>
        <video
          ref={video}
          playsInline
          controls={!edit && state === "ready"}
          poster={poster(m)}
          aria-label={"Fragmento " + m.id}
          onTimeUpdate={(e) => setPosition(e.currentTarget.currentTime)}
          onLoadedMetadata={(e) => {
            if (progress.current) e.currentTarget.currentTime = progress.current;
            progress.current = 0;
          }}
          onCanPlay={() => setState("ready")}
          onError={() => setState("failed")}
        />
        {state !== "ready" && (
          <button
            className="launch"
            onClick={play}
            disabled={state === "loading"}
            aria-label="Reproducir fragmento"
          >
            <span>
              {state === "loading" ? (
                <LoaderCircle className="turn" />
              ) : (
                <Play size={24} fill="currentColor" />
              )}
            </span>
            {state === "failed" && <b>No se pudo abrir el video. Reintentar</b>}
            {state === "loading" && <b>Preparando fragmento…</b>}
          </button>
        )}
        {edit && state === "ready" && (
          <div
            className="frame-surface"
            aria-label="Seleccionar centro del encuadre"
            onPointerDown={(e) => {
              e.currentTarget.setPointerCapture(e.pointerId);
              const box = e.currentTarget.getBoundingClientRect();
              move(
                (e.clientX - box.left) / box.width,
                (e.clientY - box.top) / box.height,
                frame?.alto ?? 0.45,
              );
            }}
            onPointerMove={(e) => {
              if (!e.currentTarget.hasPointerCapture(e.pointerId)) return;
              const box = e.currentTarget.getBoundingClientRect();
              move(
                (e.clientX - box.left) / box.width,
                (e.clientY - box.top) / box.height,
                frame?.alto ?? 0.45,
              );
            }}
          >
            {frame && (
              <div
                className="crop-frame"
                style={{
                  left: frame.x * 100 + "%",
                  top: frame.y * 100 + "%",
                  width: frame.alto * frameWidth * 100 + "%",
                  height: frame.alto * 100 + "%",
                }}
              />
            )}
          </div>
        )}
      </div>
      <div className={"tabs detail-tabs" + (script ? " has-script" : "")}>
        {["Ficha", "Encuadre 9:16", "Subtítulos", ...(script ? ["Guion"] : [])].map((name, i) => (
          <button key={name} aria-pressed={tab === name} onClick={() => changeTab(name)}>
            {i === 0 ? (
              <ListVideo size={16} />
            ) : i === 1 ? (
              <Crop size={15} />
            ) : i === 2 ? (
              <Captions size={16} />
            ) : (
              <GalleryHorizontalEnd size={16} />
            )}
            {name}
            {i === 1 && dirty && " •"}
          </button>
        ))}
      </div>
      {script && tab === "Guion" && (
        <ScriptReview
          script={script}
          edit={() => changeTab("Encuadre 9:16")}
          copy={copy}
          copied={copied === script.descripcion}
        />
      )}
      {tab === "Ficha" && (
        <div className="sheet">
          <h2>{m.titulo}</h2>
          <p className="publication-copy">{description}</p>
          <button className="text-action" onClick={() => copy(description)}>
            <Copy size={14} />
            {copied === description ? "Descripción copiada" : "Copiar descripción"}
          </button>
          <div className="score-title">
            <button onClick={showGuide}>
              Calidad editorial <CircleHelp size={15} />
            </button>
            <strong>{score(m)} / 100</strong>
          </div>
          <div className="dimensions">
            {dimensions.map(([name], i) => (
              <div key={name}>
                <span>{name}</span>
                <b>{m.nota[i]}/10</b>
                <div>
                  <i style={{ width: m.nota[i] * 10 + "%" }} />
                </div>
              </div>
            ))}
          </div>
          <h3>Para la edición</h3>
          <p>{m.edicion}</p>
          <a
            className="trends"
            target="_blank"
            rel="noreferrer"
            href={
              "https://trends.google.com/trends/explore?date=today%2012-m&hl=es&q=" +
              encodeURIComponent(m.busqueda)
            }
          >
            Explorar «{m.busqueda}» en Google Trends <ArrowUpRight size={15} />
          </a>
        </div>
      )}
      {edit && (
        <div className="sheet edit">
          <label>
            Fotograma · {time(position)}
            <input
              type="range"
              min={0}
              step={0.04}
              max={m.finSeg - m.inicioSeg}
              value={position}
              disabled={state !== "ready"}
              onChange={(e) => {
                const target = Number(e.target.value);
                video.current!.currentTime = target;
                setPosition(target);
                if (frame) setFrame({ ...frame, segundo: target });
              }}
            />
          </label>
          <p>Elige un fotograma y arrastra sobre la imagen para centrar el recorte.</p>
          <div className="zoom">
            <label>
              Altura del recorte
              <input
                type="range"
                min={20}
                max={100}
                value={Math.round((frame?.alto ?? 0.45) * 100)}
                onChange={(e) =>
                  move(
                    frame ? frame.x + (frame.alto * frameWidth) / 2 : 0.5,
                    frame ? frame.y + frame.alto / 2 : 0.5,
                    Number(e.target.value) / 100,
                  )
                }
              />
            </label>
            <button
              className="icon"
              title="Quitar encuadre"
              aria-label="Quitar encuadre"
              onClick={() => setFrame(null)}
            >
              <RotateCcw size={17} />
            </button>
          </div>
          {frame && (
            <p className="code-time">
              9:16 · {time(frame.segundo)} · altura {Math.round(frame.alto * 100)} %
            </p>
          )}
          <label>
            Notas para producción
            <textarea
              rows={4}
              maxLength={5000}
              value={note}
              onChange={(e) => setNote(e.target.value)}
              placeholder="A quién enfocar, cuándo abrir el plano, qué texto destacar…"
            />
          </label>
          <button
            className="primary"
            disabled={busy || !dirty}
            onClick={() => void save(m, { ...m.review, recorte: frame, nota: note })}
          >
            <Check size={17} />
            {dirty
              ? "Guardar indicaciones"
              : annotated(m)
                ? "Indicaciones guardadas"
                : "Guardar indicaciones"}
          </button>
        </div>
      )}
      {tab === "Subtítulos" && (
        <div className="sheet transcript">
          <h3>
            Whisper Base · SRT {m.desde}–{m.hasta}
          </h3>
          <p>
            {m.subtitulos.length
              ? "Transcripción automática. Verifica las palabras con el audio antes de editar."
              : "El SRT original no está disponible o ha cambiado."}
          </p>
          {m.subtitulos.map((s, i) => (
            <div key={i}>
              <time>{s.tiempo}</time>
              <span>{s.texto}</span>
            </div>
          ))}
        </div>
      )}
    </article>
  );
}

export function Reels() {
  const [library, setLibrary] = useState<Moment[]>([]);
  const [selected, setSelected] = useState(location.hash.slice(1));
  const [mobileOpen, setMobileOpen] = useState(Boolean(location.hash));
  const [tab, setTab] = useState(reviewingScripts() ? scriptTab : 0);
  const [batch, setBatch] = useState(selectedBatch);
  const [theme, setTheme] = useState("");
  const [sort, setSort] = useState("Puntuación");
  const [query, setQuery] = useState("");
  const [busy, setBusy] = useState(false);
  const [guide, setGuide] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const detail = useRef<HTMLDivElement>(null);
  const pauseReview = () =>
    detail.current
      ?.querySelectorAll<HTMLMediaElement>("video, audio")
      .forEach((player) => player.pause());
  const selectedRow = useRef<HTMLDivElement>(null);
  useEffect(() => {
    fetch("/api/reels")
      .then(async (response) => {
        if (!response.ok) throw new Error();
        setLibrary(await response.json());
      })
      .catch(() =>
        setError("No se pudo cargar el catálogo. Comprueba que Motion Studio esté activo."),
      )
      .finally(() => setLoading(false));
  }, []);

  const topics = [...new Set(library.map((m) => m.tema))].sort((a, b) => a.localeCompare(b, "es"));
  const tabs = [
    ["Todos", library.length],
    ["Guardados", library.filter((m) => m.review.favorito).length],
    ["Con indicaciones", library.filter(annotated).length],
    ["90+ puntos", library.filter((m) => score(m) >= 90).length],
    ["Guiones", library.filter((m) => scripts.has(m.id)).length],
  ];
  const filtered = useMemo(() => {
    const terms = normalize(query).trim().split(/\s+/);
    const results = library.filter((m) => {
      if ((tab === 1 && !m.review.favorito) || (tab === 2 && !annotated(m))) return false;
      if (tab === 3 && score(m) < 90) return false;
      if (tab === scriptTab) {
        const script = scripts.get(m.id);
        if (!script || (batch && batchOf(script) !== batch)) return false;
      }
      if (theme && theme !== m.tema) return false;
      const haystack = normalize(
        [m.id, m.tema, m.titulo, scripts.get(m.id)?.descripcion, m.descripcion, m.busqueda, m.edicion, m.review.nota].join(" "),
      );
      return terms.every((term) => haystack.includes(term));
    });
    return results.sort((a, b) => {
      if (sort === "Cronológico") return a.inicioSeg - b.inicioSeg;
      if (sort === "Más cortos")
        return duration(a, tab === scriptTab) - duration(b, tab === scriptTab);
      return score(b) - score(a) || a.inicioSeg - b.inicioSeg;
    });
  }, [library, query, tab, theme, sort, batch]);
  const index = Math.max(
    0,
    filtered.findIndex((m) => m.id === selected),
  );
  const current = filtered[index];
  useEffect(() => {
    function jumpToId() {
      const id = location.hash.slice(1);
      if (!library.some((m) => m.id === id) || !canChange()) {
        history.replaceState(
          null,
          "",
          location.pathname + location.search + (current ? "#" + current.id : ""),
        );
        return;
      }
      setQuery("");
      setTheme("");
      setTab(reviewingScripts() && scripts.has(id) ? scriptTab : 0);
      setBatch(selectedBatch());
      setSelected(id);
      setMobileOpen(true);
    }
    window.addEventListener("hashchange", jumpToId);
    return () => window.removeEventListener("hashchange", jumpToId);
  }, [library, current, busy]);
  useEffect(() => {
    if (loading) return;
    const url = new URL(location.href);
    if (tab === scriptTab) url.searchParams.set("guiones", "1");
    else url.searchParams.delete("guiones");
    if (tab === scriptTab && batch) url.searchParams.set("lote", String(batch));
    else url.searchParams.delete("lote");
    url.hash = "";
    if (!current) {
      setMobileOpen(false);
      history.replaceState(null, "", url);
      return;
    }
    const showId = mobileOpen || !window.matchMedia("(max-width: 860px)").matches;
    if (showId) url.hash = current.id;
    history.replaceState(null, "", url);
    if (detail.current) detail.current.scrollTop = 0;
    if (selectedRow.current) {
      const row = selectedRow.current;
      const list = row.parentElement!;
      const offset = row.offsetTop - list.scrollTop;
      if (offset < 0 || offset + row.offsetHeight > list.clientHeight) {
        list.scrollTop = row.offsetTop - (list.clientHeight - row.offsetHeight) / 2;
      }
    }
  }, [current?.id, sort, theme, tab, query, loading, mobileOpen, batch]);

  function canChange() {
    if (busy) return false;
    return (
      !detail.current?.querySelector('[data-dirty="true"]') ||
      window.confirm("Tienes indicaciones sin guardar. ¿Descartarlas y continuar?")
    );
  }
  function select(moment: Moment) {
    if (moment.id !== current?.id && !canChange()) return;
    setSelected(moment.id);
    setMobileOpen(true);
  }

  async function save(m: Moment, review: Review) {
    if (busy) return false;
    if (tab === 1 && !review.favorito && m.id === current?.id && !canChange()) return false;
    setBusy(true);
    try {
      const res = await fetch("/api/reels/" + m.id, {
        method: "PUT",
        headers: { "content-type": "application/json" },
        body: JSON.stringify(review),
      });
      const saved = await res.json();
      if (!res.ok) throw new Error(saved.error);
      setLibrary((prev) =>
        prev.map((item) => (item.id === m.id ? { ...item, review: saved } : item)),
      );
      setError("");
      return true;
    } catch (err) {
      setError(err instanceof Error ? err.message : "No se pudo guardar la ficha.");
      return false;
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className={"reels" + (mobileOpen ? " showing" : "")}>
      <header className="mast">
        <div className="wrap">
          <a href="/" className="wordmark" title="Volver a Motion Studio">
            <img src="/files/styles/el-frontend-v2/assets/logo/ElFrontend-logo.svg" alt="" />
            ElFrontend
          </a>
          <span className="section-name">Sala de reels</span>
          <button className="how" onClick={() => setGuide(true)} aria-label="Cómo se puntúa">
            <CircleHelp size={17} />
            <span>Cómo se puntúa</span>
          </button>
          <button
            className="export"
            disabled={!filtered.length}
            onClick={() => exportCSV(filtered)}
            title="Descargar la selección filtrada"
          >
            <Download size={16} />
            Exportar CSV
          </button>
        </div>
      </header>
      <div className="wrap">
        <div className="event">
          <div className="event-art" />
          <div className="event-text">
            <h1>
              Encuentro de
              <br />
              desarrolladores cubanos <span>2026</span>
            </h1>
            <p>
              <Film size={15} />
              {library.length} momentos <i />
              <Clock3 size={15} />3 h 53 min <i />
              29 dic 2026
            </p>
            <Opening pauseReview={pauseReview} />
          </div>
        </div>
        {error && (
          <p className="error" role="alert">
            {error}
            <button className="icon" onClick={() => setError("")}>
              <X size={16} />
            </button>
          </p>
        )}
        <div className="reels-grid">
          <section className="reels-library">
            <nav className="tabs filters" aria-label="Selección de reels">
              {tabs.map(([name, count], i) => (
                <button
                  key={name}
                  aria-pressed={tab === i}
                  onClick={() => {
                    if (canChange()) {
                      setTab(i);
                      setSelected("");
                    }
                  }}
                >
                  {i === 3 ? "90+" : name}
                  <span>{count}</span>
                </button>
              ))}
            </nav>
            {tab === scriptTab && batches.length > 1 && (
              <div className="batch-filter" role="group" aria-label="Lote de guiones">
                {[0, ...batches].map((number) => (
                  <button
                    key={number}
                    aria-pressed={batch === number}
                    onClick={() => {
                      if (batch !== number && canChange()) {
                        setBatch(number);
                        setSelected("");
                      }
                    }}
                  >
                    {number ? "Lote " + number : "Todos los lotes"}
                  </button>
                ))}
                {batch > 0 && <BatchDownload key={batch} batch={batch} />}
              </div>
            )}
            <div className="tools">
              <div className="search">
                <Search size={17} />
                <input
                  type="search"
                  aria-label="Buscar por ID o texto"
                  placeholder="Buscar por ID o tema…"
                  value={query}
                  onChange={(e) => {
                    if (canChange()) {
                      setQuery(e.target.value);
                      setSelected("");
                    }
                  }}
                />
              </div>
              <label className="select">
                <Filter size={15} />
                <span>{theme || "Temas"}</span>
                <ChevronDown size={13} />
                <select
                  value={theme}
                  aria-label="Tema"
                  onChange={(e) => {
                    if (canChange()) {
                      setTheme(e.target.value);
                      setSelected("");
                    }
                  }}
                >
                  <option value="">Todos los temas</option>
                  {topics.map((t) => (
                    <option key={t}>{t}</option>
                  ))}
                </select>
              </label>
              <label className="select">
                <ArrowUpDown size={15} />
                <span>{sort}</span>
                <ChevronDown size={13} />
                <select
                  value={sort}
                  aria-label="Ordenar por"
                  onChange={(e) => {
                    if (canChange()) {
                      setSort(e.target.value);
                      setSelected("");
                    }
                  }}
                >
                  {["Puntuación", "Cronológico", "Más cortos"].map((t) => (
                    <option key={t}>{t}</option>
                  ))}
                </select>
              </label>
            </div>
            {(query || theme) && (
              <div className="result-count">
                <span>{filtered.length} resultados</span>
                <button
                  onClick={() => {
                    if (canChange()) {
                      setQuery("");
                      setTheme("");
                    }
                  }}
                >
                  Limpiar filtros <X size={13} />
                </button>
              </div>
            )}
            <div className="moments">
              {!filtered.length && (
                <p className="no-results">
                  {loading ? "Cargando momentos…" : "No hay momentos en esta selección."}
                </p>
              )}
              {filtered.map((m) => (
                <div
                  key={m.id}
                  className="moment"
                  ref={current === m ? selectedRow : null}
                  data-current={current === m}
                >
                  <button onClick={() => select(m)} className="pick" aria-pressed={current === m}>
                    <span className="thumb">
                      <img loading="lazy" src={poster(m)} alt="" />
                      <b>{durationLabel(m, tab === scriptTab)}</b>
                    </span>
                    <span className="headline">
                      <span className="row-info">
                        <span className="id">{m.id}</span>
                        {m.tema}
                        {annotated(m) && <MessageSquare size={13} aria-label="Con indicaciones" />}
                      </span>
                      <strong>{m.titulo}</strong>
                      <span className="code-time">{interval(m)}</span>
                    </span>
                    <span className="rank" aria-label={score(m) + " puntos"}>
                      {score(m)}
                      <small>/100</small>
                    </span>
                  </button>
                  <Favorite
                    moment={m}
                    busy={busy}
                    toggle={() => void save(m, { ...m.review, favorito: !m.review.favorito })}
                  />
                </div>
              ))}
            </div>
          </section>
          <div className="review" ref={detail}>
            {current ? (
              <Details
                key={current.id}
                moment={current}
                showScript={tab === scriptTab}
                previous={filtered[index - 1]}
                next={filtered[index + 1]}
                back={() => {
                  if (canChange()) {
                    setMobileOpen(false);
                    pauseReview();
                  }
                }}
                busy={busy}
                save={save}
                select={select}
                showGuide={() => setGuide(true)}
              />
            ) : (
              <div className="empty">
                <Film size={34} />
                <p>{loading ? "Cargando…" : "Elige otro tema o cambia la selección."}</p>
              </div>
            )}
          </div>
        </div>
      </div>
      {guide && <Guide close={() => setGuide(false)} />}
    </main>
  );
}
