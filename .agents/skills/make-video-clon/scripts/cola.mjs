#!/usr/bin/env node
// La cola de Obsidian es la única fuente de estado. Una ficha por producción.
import {
  existsSync,
  mkdirSync,
  readFileSync,
  writeFileSync,
  readdirSync,
  renameSync,
  unlinkSync,
  statSync,
} from 'node:fs';
import { join, resolve } from 'node:path';
import { homedir } from 'node:os';
import { pathToFileURL } from 'node:url';
import { execFileSync } from 'node:child_process';

const root = resolve(import.meta.dirname, '../../../..');
const folder = resolve(
  process.env.REELS_DIR || join(homedir(), 'Documents/obsidian/elfrontend/ELFrontend/Reels'),
);
const board = join(folder, 'Cola de reels.md');
const library = process.env.REELS_MEDIA || join(homedir(), 'Documents/youtube/Videos/Yo Oficina');
const read = (path) => readFileSync(path, 'utf8');
const link = (path) => pathToFileURL(path).href;
const error = (message) => {
  throw new Error(message);
};
const phases = {
  analisis: 'Análisis',
  guion: 'Por aprobar',
  montaje: 'En montaje',
  revision: 'En revisión',
  bloqueo: 'Bloqueado',
  listo: 'Listo',
};
const template = `# Cola de reels

Pega un enlace por línea debajo de **Cola**. El orden de arriba abajo fija la prioridad. También puedes usar tareas de Obsidian o una ruta local absoluta.

    - [ ] URL
    - [ ] URL | Idea o indicaciones | Carpeta o archivo local

En Codex usa \`$make-video-clon 2\` para los dos próximos pendientes, \`$make-video-clon lista\` para consultar y \`$make-video-clon continuar\` para retomar los abiertos. El enlace de estado abre la ficha con los avances, archivos y descripción. La marca indica que el MP4 está listo para revisar y publicar.

- [Material predeterminado](${link(library)})
- [Abrir carpeta de MP4](${link(join(root, 'out'))})

## Cola

`;

function key(ref) {
  if (!/^https?:\/\//i.test(ref)) return ref;
  const url = new URL(ref);
  const ig =
    /(^|\.)instagram\.com$/i.test(url.hostname) &&
    url.pathname.match(/^\/(?:[^/]+\/)?(?:reels?|p|tv)\/([\w-]+)/);
  if (ig) return 'instagram/' + ig[1];
  url.hash = '';
  for (const p of [...url.searchParams.keys()])
    if (/^(utm_|igsh|bqrl|fbclid)/i.test(p)) url.searchParams.delete(p);
  return url.href;
}

function parse(lines) {
  const start = lines.findIndex((line) => line.trim() === '## Cola');
  if (start < 0) error('Falta el encabezado ## Cola en ' + board);
  const entries = [],
    ids = new Set(),
    seen = new Set();
  let fence = false;
  for (let i = start + 1; i < lines.length; i++) {
    const line = lines[i].trim();
    if (/^```/.test(line)) {
      fence = !fence;
      continue;
    }
    if (fence || !line) continue;
    if (/^#{1,2} /.test(line)) break;
    const state = line.match(/ · \[\[(clon-\d+)\|([^\]]+)\]\]$/);
    const done = /^[-*] \[[xX]\]/.test(line);
    const raw = line
      .slice(0, state?.index ?? line.length)
      .replace(/^[-*]\s+(?:\[[ xX]\]\s*)?/, '')
      .trim();
    let [first, idea = '', material = library] = raw.split(/\s*\|\s*/);
    // Admite instrucciones antes de un enlace final. En Markdown manda el destino.
    const trailing = first.match(/^(.+?)\s+(?:\[[^\]]*\]\((https?:\/\/[^\s]+)\)|<(https?:\/\/[^\s>]+)>|(https?:\/\/\S+))$/i);
    if (trailing && !/^(?:https?:\/\/|\/|~\/)/i.test(first)) {
      const [, description, markdown, angled, bare] = trailing;
      first = markdown || angled || bare;
      idea = [description, idea].filter(Boolean).join(' · ');
      const path = description.match(/(?:carpeta|archivo)\s+(['"])(\/[^'"]+|~\/[^'"]+)\1/i);
      if (path && material === library) material = path[2];
    }
    const ref = first.replace(/^\[.*?\]\((.+)\)$/, '$1').replace(/^<(.+)>$/, '$1');
    if (!/^(https?:\/\/\S+|\/.*|~\/.*)$/i.test(ref)) {
      if (state || /^[-*] \[.\]/.test(line)) error('Revisa la referencia en la línea ' + (i + 1));
      continue;
    }
    const id = state?.[1];
    if (id && ids.has(id)) error('Ficha repetida en Obsidian: ' + id);
    if (id) ids.add(id);
    entries.push({
      i,
      raw,
      id,
      ref,
      idea,
      material,
      estado: done ? 'Listo' : state?.[2] || 'Pendiente',
    });
    if (done || id) seen.add(key(ref));
  }
  for (const item of entries) {
    if (item.estado !== 'Pendiente') continue;
    if (seen.has(key(item.ref))) item.estado = 'Duplicado';
    seen.add(key(item.ref));
  }
  return entries;
}

function verify(id) {
  const dir = join(root, 'videos', id),
    mp4 = join(root, 'out', id + '.mp4');
  const caption = read(join(dir, 'instagram.md')).trim();
  if (!caption) error('Falta la descripción de Instagram');
  const artifacts = join(dir, '.hyperframes/artifacts');
  const checks = join(artifacts, 'checks');
  const latest = readdirSync(checks)
    .filter((f) => f.endsWith('.json'))
    .map((f) => join(checks, f))
    .sort((a, b) => statSync(b).mtimeMs - statSync(a).mtimeMs)[0];
  if (!latest) error('Falta npm run check');
  const report = JSON.parse(read(latest));
  if (!report.ok || report.browserSkipped || report.lint?.warningCount) error('Revisa el último check');
  if (!readdirSync(join(artifacts, 'snapshots'), { recursive: true }).some((f) => f.endsWith('.png')))
    error('Faltan snapshots');
  const info = JSON.parse(
    execFileSync(
      'ffprobe',
      [
        '-v',
        'error',
        '-select_streams',
        'v:0',
        '-show_entries',
        'stream=width,height,duration',
        '-of',
        'json',
        mp4,
      ],
      { encoding: 'utf8' },
    ),
  ).streams[0];
  if (!(info?.width && info.height && +info.duration > 0)) error('MP4 inválido');
  return `\n## Entrega\n\n[Abrir MP4](${link(mp4)}) · ${info.width} × ${info.height} · ${+info.duration} s · [Proyecto](${link(dir)})\n\n## Descripción sugerida para Instagram\n\n${caption}\n`;
}

function queue(command, arg, phase, note) {
  const original = read(board),
    newline = original.includes('\r\n') ? '\r\n' : '\n';
  const lines = original.split(/\r?\n/),
    entries = parse(lines);
  const changes = [];
  if (command === 'tomar') {
    if (!/^[1-9]\d*$/.test(arg ?? '1') || !Number.isSafeInteger(Number(arg ?? '1')))
      error('Cantidad inválida');
    let next = 1;
    for (const item of entries.filter((e) => e.estado === 'Pendiente').slice(0, Number(arg ?? '1'))) {
      let id;
      do {
        id = 'clon-' + String(next++).padStart(3, '0');
      } while (
        entries.some((e) => e.id === id) ||
        existsSync(join(folder, id + '.md')) ||
        existsSync(join(root, 'videos', id)) ||
        existsSync(join(root, 'out', id + '.mp4'))
      );
      item.id = id;
      changes.push([
        item,
        'analisis',
        `# ${id}\n\n[[Cola de reels]] · ${item.ref}\n\n${item.idea}\n\nMaterial previsto · ${item.material}\n\n## Avance\n`,
      ]);
    }
  } else if (command === 'avance' || command === 'terminar') {
    const item = entries.find((e) => e.id === arg && arg);
    if (!item || item.estado === 'Listo') error('Ficha inexistente o ya terminada');
    if (command === 'terminar') phase = 'listo';
    else if (!Object.hasOwn(phases, phase) || phase === 'listo' || !note?.trim())
      error('Indica etapa y detalle del avance');
    changes.push([item, phase, '']);
  } else if (command !== 'lista')
    error('Usa init, lista, tomar N, avance ID ETAPA DETALLE o terminar ID');
  const result = command === 'lista' ? entries : changes.map(([item]) => item);
  for (const [item, stage, header] of changes) {
    const file = join(folder, item.id + '.md');
    const detail = stage === 'listo' ? verify(item.id) : header ? 'Referencia reservada' : note;
    item.estado = phases[stage];
    lines[item.i] = `- [${stage === 'listo' ? 'x' : ' '}] ${item.raw} · [[${item.id}|${item.estado}]]`;
    if (read(board) !== original) error('Cambió la cola. Vuelve a leerla.');
    writeFileSync(
      file,
      header + `\n- ${new Date().toLocaleString('es-ES')} · **${item.estado}** · ${detail}\n`,
      { flag: header ? 'wx' : 'a' },
    );
  }
  if (changes.length) {
    if (read(board) !== original) error('Obsidian editó la cola. Revisa las fichas antes de continuar.');
    const tmp = board + '.' + process.pid + '.tmp';
    writeFileSync(tmp, lines.join(newline), { flag: 'wx' });
    renameSync(tmp, board);
  }
  return {
    cola: board,
    elementos: result.map(({ i, raw, ...e }) => ({
      ...e,
      ficha: e.id ? join(folder, e.id + '.md') : undefined,
    })),
  };
}

function main(command = 'lista', ...args) {
  if (command === 'init') {
    mkdirSync(folder, { recursive: true });
    if (!existsSync(board)) writeFileSync(board, template, { flag: 'wx' });
    return { cola: board };
  }
  if (command === 'lista') return queue(command);
  const lock = board + '.lock';
  writeFileSync(lock, String(process.pid), { flag: 'wx' });
  try {
    return queue(command, ...args);
  } finally {
    unlinkSync(lock);
  }
}
try {
  console.log(JSON.stringify(main(...process.argv.slice(2)), null, 2));
} catch (err) {
  console.error(err.message);
  process.exitCode = 1;
}
