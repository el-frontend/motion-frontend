import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import {
  copyFileSync,
  linkSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { join, resolve } from "node:path";
import catalog from "../../../../studio/reels/encuentro.json" with { type: "json" };

const [lote, ...ids] = process.argv.slice(2);
assert(
  /^\d+$/.test(lote) && ids.length && new Set(ids).size === ids.length,
  "Indica el lote y los ID sin repetir. Ejemplo → 01 EDC-107 EDC-046",
);
const root = resolve(import.meta.dirname, "../../../..");
const out = join(root, "out");
const year = catalog.video.match(/\d{4}/)[0];
const name = "Encuentro-" + year + "-reels-" + lote + ".zip";
const run = (cmd, args, cwd = root) => execFileSync(cmd, args, { cwd, encoding: "utf8" });
const read = (path) => readFileSync(path, "utf8");
const work = mkdtempSync(join(out, ".reels-"));
const summary = ["# Encuentro de Desarrolladores Cubanos " + year + " · Lote " + lote];

function checkSrt(text, duration) {
  let end = 0;
  const ms = (s) => {
    assert.match(s, /^\d{2}:\d{2}:\d{2},\d{3}$/);
    const [h, m, sec, frac] = s.split(/[:,]/).map(Number);
    return ((h * 60 + m) * 60 + sec) * 1000 + frac;
  };
  for (const [i, block] of text
    .trim()
    .split(/\r?\n\r?\n/)
    .entries()) {
    const [id, timeline, ...lines] = block.split(/\r?\n/);
    assert(
      Number(id) === i + 1 &&
        lines.length &&
        lines.length <= 2 &&
        lines.every((line) => line.trim()),
    );
    const [start, stop] = timeline.split(" --> ").map(ms);
    assert(
      start >= end && stop > start && stop <= Math.round(duration * 1000),
      "Revisar " + timeline,
    );
    end = stop;
  }
}

function apertura() {
  const slug = "edc-000-entre-amigos";
  const folder = join(root, "videos", slug);
  const { fps, duracion } = JSON.parse(read(join(folder, "montaje.json")));
  const descripcion = read(join(folder, "script.md"))
    .split(/^## Descripción\s*$/m)[1]
    ?.trim();
  assert(descripcion && duracion === fps * 60, "Revisar la apertura y su descripción");
  return {
    id: "EDC-000",
    slug,
    fps,
    duracion,
    descripcion,
    fotogramas: [{ reel: Math.round(fps * 56.1) }],
  };
}

try {
  for (const id of ids) {
    const moment = catalog.momentos.find((item) => item.id === id);
    assert(moment || id === "EDC-000", "ID desconocido " + id);
    const plan =
      id === "EDC-000"
        ? apertura()
        : JSON.parse(read(join(root, "studio/reels/guiones", id + ".json")));
    const { slug, duracion, fps, descripcion, fotogramas } = plan;
    assert(
      plan.id === id &&
        /^edc-\d{3,}-[a-z0-9-]+$/.test(slug) &&
        slug.startsWith(id.toLowerCase() + "-"),
    );
    const video = join(out, slug + ".mp4");
    const srt = join(root, "videos", slug, "subtitulos.srt");
    const {
      streams: [v, a],
    } = JSON.parse(run("ffprobe", ["-v", "error", "-show_streams", "-of", "json", video]));
    assert.deepEqual(
      [v.codec_name, v.width, v.height, v.r_frame_rate, Number(v.nb_frames)],
      ["h264", 1080, 1920, fps + "/1", duracion],
    );
    assert(a.codec_name === "aac" && Math.abs(Number(a.duration) - duracion / fps) < 1 / fps);
    checkSrt(read(srt), duracion / fps);
    const folder = join(work, id);
    mkdirSync(folder);
    linkSync(video, join(folder, slug + ".mp4"));
    copyFileSync(srt, join(folder, slug + ".srt"));
    const still = join(folder, "portada.jpg");
    run("ffmpeg", [
      "-nostdin",
      "-v",
      "error",
      "-ss",
      String(fotogramas[0].reel / fps),
      "-i",
      video,
      "-frames:v",
      "1",
      "-q:v",
      "2",
      still,
    ]);
    copyFileSync(still, join(out, slug + ".jpg"));
    writeFileSync(join(folder, "descripcion.txt"), descripcion.trim() + "\n");
    console.log(id, duracion, "fotogramas");
    if (id === "EDC-000") {
      summary.push("## EDC-000 · Entre amigos", "Apertura · 60 s", descripcion);
      continue;
    }
    const score = moment.nota.reduce((total, n, i) => total + n * [3, 3, 2, 2][i], 0);
    summary.push(
      "## " + id + " · " + moment.titulo,
      plan.ponente +
        " · " +
        (duracion / fps).toLocaleString("es", { maximumFractionDigits: 2 }) +
        " s · Nota editorial " +
        score +
        "/100",
      descripcion,
    );
  }
  writeFileSync(join(work, "descripciones.md"), summary.join("\n\n") + "\n");
  run("zip", ["-q", "-0", "-r", name, "descripciones.md", ...ids], work);
  run("unzip", ["-tq", name], work);
  // Publicar el archivo completo en el disco local sin reemplazar entregas anteriores.
  linkSync(join(work, name), join(out, name));
  console.log(join(out, name));
} finally {
  rmSync(work, { recursive: true, force: true });
}
