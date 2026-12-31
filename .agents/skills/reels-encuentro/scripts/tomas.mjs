import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, renameSync, rmSync } from "node:fs";
import { homedir } from "node:os";
import { join, resolve } from "node:path";
import assert from "node:assert/strict";
import catalog from "../../../../studio/reels/encuentro.json" with { type: "json" };

const root = resolve(import.meta.dirname, "../../../..");
const input = join(homedir(), "Movies", catalog.video);
const read = (path) => JSON.parse(readFileSync(path, "utf8"));
const ids = process.argv.slice(2);
assert(ids.length, "Indica al menos un ID del catálogo, por ejemplo EDC-107.");

function extract(folder, name, fps, { entrada, salida, fundidoVoz }, window, sound, avatar, cursor) {
  // La cámara se delimita dentro de la celda. El lienzo 9:16 se compone después.
  const [x, y, width, height] = window.map((n) => Math.floor(n / 2) * 2);
  const count = salida - entrada;
  const time = (frames) => (frames / fps).toFixed(8);
  // Dos fotogramas de fundido en la pausa previa a una frase ajena al corte.
  if (fundidoVoz !== undefined) {
    assert(Number.isInteger(fundidoVoz) && fundidoVoz >= 0 && fundidoVoz + 2 <= count);
  }
  const target = join(folder, name + ".mp4");
  const tmp = join(folder, name + ".tmp.mp4");
  const mask = join(folder, name + ".cursor.pgm");
  try {
    // Recuperar el fondo bajo el puntero del directo solo mientras permanece inmóvil.
    let cleanup = "";
    if (cursor && entrada < cursor.end) {
      assert([cursor.x, cursor.y, cursor.end].every(Number.isInteger));
      const arrow = [[-3,-3],[2,-3],[13,10],[8,12],[10,18],[3,20],[0,14],[-3,16]];
      const polygon = arrow.map(([dx, dy]) => [cursor.x - x + dx, cursor.y - y + dy].join(",")).join(" ");
      execFileSync("magick", [
        "-size", width + "x" + height, "xc:black", "-fill", "white",
        "-draw", "polygon " + polygon, "-depth", "8", mask,
      ]);
      cleanup = ",removelogo=" + mask + ":enable='lt(n," + (cursor.end - entrada) + ")'";
    }
    execFileSync("ffmpeg", [
      "-nostdin",
      "-y",
      "-v",
      "error",
      "-ss",
      time(entrada),
      "-i",
      input,
      // Al cambiar de posición la cuadrícula, mantener el avatar real del primer plano.
      ...(avatar === undefined ? [] : ["-ss", time(avatar), "-i", input]),
      "-t",
      time(count),
      "-map",
      avatar === undefined ? "0:v:0" : "1:v:0",
      "-vf",
      "crop=" + [width, height, x, y].join(":") + ",setsar=1" + cleanup +
        (avatar === undefined ? "" : ",trim=end_frame=1,tpad=stop_mode=clone:stop=-1"),
      "-fps_mode",
      "cfr",
      "-r",
      String(fps),
      "-c:v",
      "libx264",
      "-preset",
      "fast",
      "-crf",
      "12",
      "-g",
      String(fps),
      "-pix_fmt",
      "yuv420p",
      ...(sound ? ["-map", "0:a:0", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"] : ["-an"]),
      ...(sound && fundidoVoz !== undefined
        ? ["-af", "afade=t=out:st=" + time(fundidoVoz) + ":d=" + time(2)]
        : []),
      "-movflags",
      "+faststart",
      tmp,
    ]);
    const { streams } = JSON.parse(
      execFileSync("ffprobe", [
        "-v",
        "error",
        "-show_entries",
        "stream=codec_type,nb_frames,duration",
        "-of",
        "json",
        tmp,
      ]),
    );
    assert.equal(Number(streams[0].nb_frames), count);
    if (sound) assert.ok(Math.abs(Number(streams[1].duration) - count / fps) < 1 / fps);
    renameSync(tmp, target);
    console.log(name, count, "fotogramas", time(count), "s");
  } finally {
    rmSync(tmp, { force: true });
    rmSync(mask, { force: true });
  }
}

for (const id of ids) {
  assert(catalog.momentos.some((m) => m.id === id));
  const plan = read(join(root, "studio/reels/guiones", id + ".json"));
  assert(plan.id === id && /^edc-\d+-[a-z0-9-]+$/.test(plan.slug));
  const folder = join(root, "videos", plan.slug, "assets/tomas");
  mkdirSync(folder, { recursive: true });
  console.log(plan.id, plan.ponente);
  const avatar = plan.avatarFijo ? plan.fotogramas[0].original : undefined;
  plan.cortes.forEach((cut, i) => extract(folder, "voz-" + (i + 1), plan.fps, cut, plan.ventana, true, avatar, plan.cursor));
  if (plan.reaccion) extract(folder, "reaccion", plan.fps, plan.cortes.at(-1), plan.reaccion, false);
}
