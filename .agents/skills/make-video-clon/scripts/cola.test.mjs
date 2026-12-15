import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import {
  copyFileSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  rmSync,
  writeFileSync,
  appendFileSync,
} from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

test('Selecciona N, conserva anotaciones y evita duplicados al retomar', (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'reels-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const script = join(dir, '.agents/skills/make-video-clon/scripts/cola.mjs');
  mkdirSync(join(script, '..'), { recursive: true });
  copyFileSync(join(import.meta.dirname, 'cola.mjs'), script);
  function run(...args) {
    const r = spawnSync(process.execPath, [script, ...args], {
      env: { ...process.env, REELS_DIR: dir },
      encoding: 'utf8',
    });
    if (r.status !== 0) throw Error(r.stderr);
    return JSON.parse(r.stdout);
  }
  const { cola } = run('init');
  appendFileSync(
    cola,
    `- [x] https://instagram.com/reel/abc/
https://www.instagram.com/reel/abc/?igsh=123
- [ ] https://example.org/uno | Idea | /Mis tomas
- [ ] https://example.org/uno?utm_source=post
/Archivo con espacios.mov
- [ ] [Enlace](https://example.org/tres)
## Apuntes
- [ ] No tocar
`,
  );
  run('init');
  assert.throws(() => run('tomar', '-1'));
  const [a, b] = run('tomar', '2').elementos;
  assert.equal(a.material, '/Mis tomas');
  assert.equal(b.ref, '/Archivo con espacios.mov');
  assert.equal(run('tomar', '2').elementos[0].ref, 'https://example.org/tres');
  assert.deepEqual(run('tomar', '2').elementos, []);
  appendFileSync(a.ficha, 'Mi comentario\n');
  run('avance', a.id, 'guion', 'Pendiente de aprobación');
  run('avance', b.id, 'bloqueo', 'Falta un archivo');
  assert.throws(() => run('terminar', a.id));
  assert.equal(run('lista').elementos.find((e) => e.id === a.id).estado, 'Por aprobar');
  const p = join(dir, 'videos', a.id);
  mkdirSync(join(p, '.hyperframes/artifacts/checks'), { recursive: true });
  mkdirSync(join(p, '.hyperframes/artifacts/snapshots'), { recursive: true });
  mkdirSync(join(dir, 'out'));
  writeFileSync(join(p, 'instagram.md'), '¿Qué opinas?');
  writeFileSync(
    join(p, '.hyperframes/artifacts/checks/report.json'),
    JSON.stringify({ ok: true, browserSkipped: false, lint: { warningCount: 0 } }),
  );
  const video = join(dir, 'out', a.id + '.mp4');
  assert.throws(() => run('terminar', a.id));
  const gen = spawnSync('ffmpeg', [
    '-v',
    'error',
    '-f',
    'lavfi',
    '-i',
    'color=s=108x192:d=1',
    video,
    '-frames:v',
    '1',
    join(p, '.hyperframes/artifacts/snapshots/frame.png'),
  ]);
  assert.equal(gen.status, 0, gen.stderr.toString());
  assert.equal(run('terminar', a.id).elementos[0].estado, 'Listo');
  assert.throws(() => run('terminar', a.id));
  const content = readFileSync(a.ficha, 'utf8');
  for (const s of ['Mi comentario', '¿Qué opinas?', a.id + '.mp4']) assert.ok(content.includes(s));
  assert.ok(readFileSync(cola, 'utf8').includes('## Apuntes\n- [ ] No tocar'));
});

test('Extrae instrucciones y destino Markdown sin perder la etiqueta del usuario', (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'remixes-'));
  t.after(() => rmSync(dir, {recursive:true,force:true}));
  const board = join(dir, 'Cola de reels.md');
  const request = "Haz un remix con la carpeta '/Mi oficina' [https://instagram.com/reels/uno/](https://instagram.com/reels/dos/)";
  writeFileSync(board, '## Cola\n- [ ] '+request+'\n- [ ] Otro https://instagram.com/reel/dos/\n');
  const run = (...args) => {
    const r = spawnSync(process.execPath,[join(import.meta.dirname,'cola.mjs'),...args],
      {encoding:'utf8',env:{...process.env,REELS_DIR:dir}});
    assert.equal(r.status,0,r.stderr);
    return JSON.parse(r.stdout).elementos;
  };
  assert.equal(run('lista')[1].estado,'Duplicado');
  const items = run('tomar','2');
  assert.equal(items.length,1);
  assert.equal(items[0].material,'/Mi oficina');
  assert.equal(items[0].ref,'https://instagram.com/reels/dos/');
  assert.match(items[0].idea,/Haz un remix/);
  assert.ok(readFileSync(board,'utf8').includes(request));
  assert.equal(run('lista')[0].id,items[0].id);
});
