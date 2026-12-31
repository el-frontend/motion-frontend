import { readFile, readdir } from "node:fs/promises";
import { homedir } from "node:os";
import { join, resolve } from "node:path";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { createReelLibrary } from "../../../../studio/server/reels.mjs";
import catalog from "../../../../studio/reels/encuentro.json" with { type: "json" };

const root = resolve(import.meta.dirname, "../../../..");
const [action = "validar", first, last, path] = process.argv.slice(2);
const video = join(homedir(), "Movies", catalog.video);
const raw = await readFile(path || video.replace(/\.mp4$/i, ".srt"));
const hash = createHash("sha256").update(raw).digest("hex");
const toSeconds = (time) => time.split(":").reduce((n, part) => n * 60 + Number(part), 0);
const cues = raw
  .toString("utf8")
  .replace(/^\uFEFF/, "")
  .trim()
  .split(/\r?\n\s*\r?\n/)
  .map((block, i) => {
    const [id, time, ...lines] = block.split(/\r?\n/);
    const [inicio, fin] = time.replaceAll(",", ".").split(/\s+-->\s+/);
    assert(
      +id === i + 1 && toSeconds(inicio) < toSeconds(fin) && lines.length,
      "Subtítulo inválido " + id,
    );
    return { id: +id, inicio, fin, texto: lines.join(" ") };
  });

function print(start, end) {
  assert(
    Number.isInteger(start) && Number.isInteger(end) && start > 0 && end >= start && end <= cues.length,
  );
  for (const cue of cues.slice(start - 1, end)) {
    console.log(cue.id, cue.inicio, cue.texto);
  }
}

if (action === "leer") {
  console.log(cues.length, "entradas · SHA-256", hash);
  print(Number(first), Number(last));
} else {
  assert.equal(hash, catalog.huella, "El SRT cambió. Reconciliar los tiempos antes de usar las fichas.");
  assert.equal(cues.length, catalog.entradas);
  const moments = await createReelLibrary(root).list();
  if (action === "ficha") {
    const moment = moments.find((m) => m.id === first);
    assert(moment, "ID desconocido");
    const { subtitulos, ...summary } = moment;
    console.log(JSON.stringify(summary, null, 2));
    const crop = moment.review.recorte;
    if (crop) {
      const size = crop.alto * 1080;
      console.log(
        "x, y, ancho, alto en el original de 1920×1080",
        [crop.x * 1920, crop.y * 1080, (size * 9) / 16, size].map(Math.round),
      );
      console.log("Segundo absoluto de referencia", (moment.inicioSeg + crop.segundo).toFixed(3));
    }
    print(Math.max(1, moment.desde - 2), Math.min(cues.length, moment.hasta + 2));
  } else if (action === "siguientes") {
    const count = Number(first ?? 10);
    assert(Number.isSafeInteger(count) && count > 0, "Indica una cantidad entera positiva.");
    const dir = join(root, "studio/reels/guiones");
    const assigned = new Set(await readdir(dir));
    const score = (m) => m.nota.reduce((sum, n, i) => sum + n * (i < 2 ? 3 : 2), 0);
    const pending = moments
      .filter((m) => !assigned.has(m.id + ".json"))
      .sort((a, b) => score(b) - score(a) || a.inicioSeg - b.inicioSeg);
    console.log(pending.length, "momentos sin guion");
    for (const moment of pending.slice(0, count)) {
      console.log(moment.id, score(moment), moment.inicio, moment.titulo);
    }
  } else if (action === "validar") {
    const info = JSON.parse(
      execFileSync("ffprobe", [
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "format=duration:stream=width,height",
        "-of",
        "json",
        video,
      ]),
    );
    assert.equal(info.streams[0].width / info.streams[0].height, 16 / 9);
    const ids = new Set();
    const windows = new Set();
    const used = new Set();
    const themes = new Map();
    for (const m of moments) {
      assert(/^EDC-\d{3,}$/.test(m.id) && !ids.has(m.id), m.id);
      ids.add(m.id);
      const key = m.inicio + "/" + m.fin;
      assert(!windows.has(key), "Intervalo duplicado " + key);
      windows.add(key);
      assert(m.inicioSeg >= 0 && m.finSeg <= +info.format.duration && m.inicioSeg < m.finSeg, m.id);
      assert.equal(cues[m.desde - 1]?.inicio, m.inicio, m.id);
      assert.equal(cues[m.hasta - 1]?.fin, m.fin, m.id);
      assert.equal(m.subtitulos.length, m.hasta - m.desde + 1);
      assert(m.nota.length === 4 && m.nota.every((n) => Number.isInteger(n) && n >= 1 && n <= 10), m.id);
      assert(
        [m.tema, m.titulo, m.descripcion, m.edicion, m.busqueda].every((t) => t?.trim()),
        m.id,
      );
      themes.set(m.tema, (themes.get(m.tema) || 0) + 1);
      for (let i = m.desde; i <= m.hasta; i++) used.add(i);
    }
    for (const m of moments) {
      for (const id of m.edicion.match(/EDC-\d+/g) || []) assert(ids.has(id), id);
    }
    console.log(
      moments.length,
      "fichas válidas.",
      used.size,
      "de",
      cues.length,
      "entradas en los cortes.",
    );
    console.log(Object.fromEntries(themes));
    console.log("Tramos sin selección de al menos un minuto");
    for (let i = 0; i < cues.length; ) {
      if (used.has(i + 1)) {
        i++;
        continue;
      }
      const start = i;
      while (i < cues.length && !used.has(i + 1)) i++;
      if (toSeconds(cues[i - 1].fin) - toSeconds(cues[start].inicio) >= 60) {
        console.log(start + 1, i, cues[start].inicio, cues[i - 1].fin);
      }
    }
  } else {
    throw new Error("Usa validar, leer INICIO FIN [ruta.srt], siguientes N o ficha EDC-099.");
  }
}
