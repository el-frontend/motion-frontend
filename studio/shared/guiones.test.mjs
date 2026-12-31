import assert from "node:assert/strict";
import { readFile, readdir, access } from "node:fs/promises";
import test from "node:test";
import catalog from "../reels/encuentro.json" with { type: "json" };

const dir = new URL("../reels/guiones/", import.meta.url);
const slugs = new Set();
for (const file of (await readdir(dir)).filter((name) => /^EDC-.*\.json$/.test(name))) {
  const plan = JSON.parse(await readFile(new URL(file, dir), "utf8"));
  test(file + " conserva los tiempos de origen y cubre todo el montaje", async () => {
    const { id, slug, fps, cortes, escenas, duracion, fotogramas } = plan;
    assert.equal(file, id + ".json");
    assert.ok(catalog.momentos.some((m) => m.id === id));
    assert.ok(slug.startsWith(id.toLowerCase() + "-") && !slugs.has(slug));
    slugs.add(slug);
    for (const doc of ["brief.md", "script.md", "frame.md"]) {
      await access(new URL("../../../videos/" + slug + "/" + doc, dir));
    }
    assert.ok(Number.isInteger(fps) && fps > 0);
    assert.ok(Number.isInteger(duracion) && duracion > 0);
    for (const [x, y, w, h] of [plan.ventana, plan.reaccion].filter(Boolean)) {
      assert.ok(x >= 0 && y >= 0 && w > 0 && h > 0 && x + w <= 1920 && y + h <= 1080);
    }
    let cursor = 0;
    for (const { entrada, salida, destino, fundidoVoz } of cortes) {
      assert.ok([entrada, salida, destino].every(Number.isInteger));
      assert.ok(entrada >= 0 && salida > entrada);
      assert.equal(destino, cursor);
      if (fundidoVoz !== undefined) {
        assert.ok(
          Number.isInteger(fundidoVoz) && fundidoVoz >= 0 && fundidoVoz + 2 <= salida - entrada,
        );
      }
      cursor += salida - entrada;
    }
    assert.equal(cursor, duracion);
    cursor = 0;
    for (const { desde, hasta, nombre, voz, pantalla, visual } of escenas) {
      assert.equal(desde, cursor);
      assert.ok(Number.isInteger(hasta) && hasta > desde);
      assert.ok([nombre, voz, pantalla, visual].every((s) => s.trim()));
      cursor = hasta;
    }
    assert.equal(cursor, duracion);
    assert.equal(fotogramas.length, 4);
    let anterior = -1;
    for (const { reel, original } of fotogramas) {
      assert.ok(Number.isInteger(reel) && reel > anterior && reel < duracion);
      const corte = cortes.find(
        (c) => reel >= c.destino && reel < c.destino + c.salida - c.entrada,
      );
      assert.equal(original, corte.entrada + reel - corte.destino);
      anterior = reel;
    }
  });
}

test("EDC-000 mantiene las voces y los recortes dentro del minuto de apertura", async () => {
  const project = new URL("../../../videos/edc-000-entre-amigos/", dir);
  const html = await readFile(new URL("index.html", project), "utf8");
  const { fps, duracion, tomas, voz } = JSON.parse(
    await readFile(new URL("montaje.json", project), "utf8"),
  );
  assert.equal(duracion, 60 * fps);
  assert.equal(new Set(tomas.map((s) => s.nombre)).size, tomas.length);
  const videos = html.match(/<video\s[^>]*>/g);
  assert.equal(videos.length, tomas.length);
  for (const { nombre, original, desde, hasta, ventana } of tomas) {
    assert.ok([original, desde, hasta].every(Number.isInteger));
    assert.ok(original >= 0 && desde >= 0 && desde < hasta && hasta <= duracion);
    const [x, y, w, h] = ventana;
    assert.ok(x >= 0 && y >= 0 && w > 0 && h > 0 && x + w <= 1920 && y + h <= 1080);
    const clip = videos.find((tag) => tag.includes('src="assets/tomas/' + nombre + '.mp4"'));
    assert.ok(clip && /\bmuted\b/.test(clip), nombre);
    assert.equal(Math.round(Number(clip.match(/data-start="([^"]+)"/)[1]) * fps), desde, nombre);
    assert.equal(
      Math.round(Number(clip.match(/data-duration="([^"]+)"/)[1]) * fps),
      hasta - desde,
      nombre,
    );
  }
  for (const { inicio, original, duracion: segundos } of voz) {
    assert.ok(inicio >= 0 && original >= 0 && segundos > 0 && inicio + segundos <= duracion / fps);
  }
});
