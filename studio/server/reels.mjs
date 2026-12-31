import { execFile } from "node:child_process";
import { createHash, randomUUID } from "node:crypto";
import { mkdir, readFile, rename, rm, stat } from "node:fs/promises";
import { homedir } from "node:os";
import { basename, join } from "node:path";
import { promisify } from "node:util";
import { atomicJson, safePath } from "./store.mjs";
import catalog from "../reels/encuentro.json" with { type: "json" };

const run = promisify(execFile);
const error = (message, status) => Object.assign(new Error(message), { status });
const seconds = (time) => time.split(":").reduce((n, part) => n * 60 + Number(part), 0);
const moments = new Map(catalog.momentos.map((moment) => [moment.id, moment]));
const empty = { favorito: false, nota: "", recorte: null, revision: 0 };
const source = join(homedir(), "Movies", basename(catalog.video));

function getMoment(id) {
  const moment = moments.get(id);
  if (!moment) throw error("No existe ese reel.", 404);
  return moment;
}

function validateCrop(crop, duration) {
  if (crop === null) return null;
  const { x, y, alto, segundo } = crop || {};
  const width = (alto * 81) / 256; // 9:16 dentro de un original 16:9.
  if (
    ![x, y, alto, segundo].every(Number.isFinite) ||
    x < 0 ||
    y < 0 ||
    alto < 0.2 ||
    alto > 1 ||
    x + width > 1.00001 ||
    y + alto > 1.00001 ||
    segundo < 0 ||
    segundo > duration + 0.1
  ) {
    throw error("Revisa el encuadre vertical.", 400);
  }
  return { x, y, alto, segundo };
}

export function createReelLibrary(root) {
  const pending = new Map();
  const queue = [];
  let active = 0;
  let writes = Promise.resolve();

  async function readReview(id) {
    const path = await safePath(root, ".studio", "reels", id + ".json");
    try {
      return JSON.parse(await readFile(path, "utf8"));
    } catch (e) {
      if (e.code === "ENOENT") return empty;
      throw e;
    }
  }

  async function list() {
    const reviews = await Promise.all(catalog.momentos.map((moment) => readReview(moment.id)));
    const transcript = await readFile(source.replace(/\.mp4$/i, ".srt")).catch((e) => {
      if (e.code !== "ENOENT") throw e;
    });
    const lines =
      transcript && createHash("sha256").update(transcript).digest("hex") === catalog.huella
        ? transcript
            .toString()
            .trim()
            .split(/\r?\n\s*\r?\n/)
            .map((block) => {
              const [, timing, ...content] = block.split(/\r?\n/);
              return { tiempo: timing.split(" ")[0].slice(0, 8), texto: content.join(" ") };
            })
        : [];
    return catalog.momentos.map((moment, i) => ({
      ...moment,
      review: reviews[i],
      inicioSeg: seconds(moment.inicio),
      finSeg: seconds(moment.fin),
      subtitulos: lines.slice(moment.desde - 1, moment.hasta),
    }));
  }

  function save(id, input) {
    const moment = getMoment(id);
    const write = writes.then(async () => {
      const current = await readReview(id);
      if (input.revision !== current.revision) {
        throw error("Otra pestaña modificó esta ficha. Copia tus notas y recarga.", 409);
      }
      if (
        typeof input.favorito !== "boolean" ||
        typeof input.nota !== "string" ||
        input.nota.length > 5000
      ) {
        throw error("Revisa la nota del reel.", 400);
      }
      const review = {
        favorito: input.favorito,
        nota: input.nota,
        recorte: validateCrop(input.recorte, seconds(moment.fin) - seconds(moment.inicio)),
        revision: current.revision + 1,
      };
      await atomicJson(root, [".studio", "reels", id + ".json"], review);
      return review;
    });
    writes = write.catch(() => {});
    return write;
  }

  // Los navegadores sin HEVC también pueden revisar el fragmento con audio.
  async function extract(moment, poster, target) {
    const start = seconds(moment.inicio);
    const duration = seconds(moment.fin) - start;
    const offset = poster ? Math.min(5, duration / 3) : 0;
    const temp = target + "." + randomUUID() + (poster ? ".jpg" : ".mp4");
    const options = poster
      ? ["-frames:v", "1", "-vf", "scale=768:-2", "-q:v", "4"]
      : [
          "-t",
          duration.toFixed(3),
          "-vf",
          "scale=1280:-2",
          "-c:v",
          "libx264",
          "-preset",
          "veryfast",
          "-threads",
          "4",
          "-crf",
          "23",
          "-pix_fmt",
          "yuv420p",
          "-c:a",
          "aac",
          "-movflags",
          "+faststart",
        ];
    try {
      await run(
        "ffmpeg",
        ["-nostdin", "-v", "error", "-ss", (start + offset).toFixed(3), "-i", source, ...options, temp],
        { timeout: 120000 },
      );
      await rename(temp, target);
      return target;
    } finally {
      await rm(temp, { force: true });
    }
  }

  function pump() {
    if (active >= 3 || queue.length === 0) return;
    active++;
    const task = queue.shift();
    task().finally(() => {
      active--;
      pump();
    });
  }

  async function media(id, name) {
    const moment = getMoment(id);
    if (!["vista.jpg", "clip.mp4"].includes(name)) throw error("Medio desconocido.", 404);
    const info = await stat(source);
    const key = [id, Math.trunc(info.mtimeMs), seconds(moment.inicio), seconds(moment.fin), name].join(
      "-",
    );
    const dir = await safePath(root, ".studio", "reels", "cache");
    await mkdir(dir, { recursive: true });
    const target = await safePath(dir, key);
    try {
      if ((await stat(target)).size) return target;
    } catch (e) {
      if (e.code !== "ENOENT") throw e;
    }
    if (!pending.has(key)) {
      const poster = name === "vista.jpg";
      const job = new Promise((resolve, reject) => {
        const task = () => extract(moment, poster, target).then(resolve, reject);
        if (poster) queue.push(task);
        else queue.unshift(task);
        pump();
      });
      pending.set(
        key,
        job.finally(() => pending.delete(key)),
      );
    }
    return pending.get(key);
  }

  return { list, save, media };
}
