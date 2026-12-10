import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readFile, readdir, rm, symlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { createPreviewHtml, writeComposition } from './render.mjs';

const root = resolve(import.meta.dirname, '../..');
const episode = JSON.parse(await readFile(join(root, 'videos/noticias-ia-2026-11-16/episode.json')));
const captions = JSON.parse(await readFile(join(root, 'videos/noticias-ia-2026-11-16/captions.json')));
const preview = (extra = {}) => createPreviewHtml({ episode, captions, projectId: 'noticias-ia-2026-11-16', styleId: 'noticias-liquid-glass', ...extra });

test('preview includes all six real scene kinds, timed phases and synchronized global captions', () => {
  const html = preview();
  for (const kind of ['intro', 'metric', 'equation', 'diagram', 'alert', 'outro']) assert.match(html, new RegExp(`data-kind="${kind}"`));
  assert.match(html, /data-start="4.2" data-duration="12.4"/);
  assert.match(html, /data-start="7.323"/);
  assert.match(html, /data-start="0.303" data-duration="2.32"/);
  assert.match(html, /studio:seek/);
  assert.match(html, /studio:ready/);
  assert.match(html, /ResizeObserver/);
  assert.match(html, /Inteligencia artificial al día/);
});

test('all user text is escaped including HTML and script terminators', () => {
  const edited = structuredClone(episode);
  edited.series = '</script><script>alert(1)</script>';
  edited.scenes[1].hero = '<img src=x onerror=alert(1)>';
  edited.scenes[1].titleLines = ['a" & <b>'];
  const html = preview({ episode: edited, captions: [{ start: 1, end: 2, text: '</script><img onerror="bad">' }] });
  assert.doesNotMatch(html, /<script>alert|<img src=x|<img onerror/);
  assert.match(html, /&lt;img src=x onerror=alert\(1\)&gt;/);
  assert.match(html, /a&quot; &amp; &lt;b&gt;/);
  assert.doesNotMatch(html, /<br\b/i);
});

test('styles keep their palette and typography with restrained headline scaling', () => {
  const glass = preview();
  const web = preview({ styleId: 'noticias-elfrontend-web' });
  const editorial = preview({ styleId: 'noticias-modern-editorial' });
  const legacy = preview({ styleId: 'el-frontend' });
  assert.match(glass, /class="studio-canvas glass"/);
  assert.match(web, /class="studio-canvas web"/);
  assert.match(editorial, /class="studio-canvas modern"/);
  assert.match(legacy, /class="studio-canvas legacy"/);
  assert.match(web, /Bricolage Grotesque/);
  assert.match(editorial, /Archivo Black/);
  const edited = structuredClone(episode);
  edited.scenes[1].design = { headlineScale: 50 };
  assert.match(preview({ episode: edited }), /--headline-scale:1.4/);
});

test('writes modular deterministic composition using the same content and valid local assets', async () => {
  const projectDir = await mkdtemp(join(tmpdir(), 'motion-render-test-'));
  try {
    const result = await writeComposition({ root, projectDir, episode: { ...episode, audioMaster: undefined, scenes: episode.scenes.map(s => ({ ...s, audio: undefined })) }, captions, styleId: 'noticias-modern-editorial' });
    assert.equal(result.duration, 55);
    const html = await readFile(join(projectDir, 'index.html'), 'utf8');
    assert.match(html, /data-composition-src="compositions\/studio-02-metric.html"/);
    assert.doesNotMatch(html, /requestAnimationFrame|setTimeout|Date\.now|fetch\(|studio:seek/);
    const scene = await readFile(join(projectDir, 'compositions/studio-02-metric.html'), 'utf8');
    assert.match(scene, /data-composition-id="studio-02-metric"/);
    assert.match(scene, /data-start="7.323"/);
    assert.match(scene, /QWEN4-MAX/);
    assert.match(scene, /window\.__timelines\["studio-02-metric"\]/);
    assert.equal((scene.match(/gsap\.timeline/g) || []).length, 1);
    assert.ok((await readFile(join(projectDir, 'assets/brand/fonts/ArchivoBlack-400.woff2'))).length > 1000);
    assert.ok((await readFile(join(projectDir, 'assets/vendor/gsap.min.js'))).length > 1000);
  } finally { await rm(projectDir, { recursive: true, force: true }); }
});

test('master audio is preferred only while current, then falls back to timed per-scene audio', async () => {
  const projectDir = await mkdtemp(join(tmpdir(), 'motion-render-audio-'));
  try {
    await mkdir(join(projectDir, 'assets/vo'), { recursive: true });
    await writeFile(join(projectDir, 'assets/vo/narracion.wav'), 'test fixture');
    await writeFile(join(projectDir, 'assets/vo/01-hook.mp3'), 'test fixture');
    await writeComposition({ root, projectDir, episode, captions, styleId: 'noticias-liquid-glass' });
    let html = await readFile(join(projectDir, 'index.html'), 'utf8');
    assert.match(html, /id="studio-audio-master"/);
    assert.doesNotMatch(html, /id="studio-01-intro-audio"/);
    await writeComposition({ root, projectDir, episode: { ...episode, audioDirty: true }, captions, styleId: 'noticias-liquid-glass' });
    html = await readFile(join(projectDir, 'index.html'), 'utf8');
    assert.doesNotMatch(html, /id="studio-audio-master"/);
    assert.match(html, /id="studio-01-intro-audio"[^>]+data-start="0.22" data-duration="3.76"/);
    assert.doesNotMatch(html, /id="studio-02-metric-audio"/);
  } finally { await rm(projectDir, { recursive: true, force: true }); }
});

test('caption cues crossing a cut are clipped into both local scene timelines', () => {
  const html = preview({ captions: [{ start: 4, end: 4.5, text: 'Cruza el corte.' }] });
  assert.match(html, /id="studio-01-intro-studio-caption-0"[^>]+data-start="4" data-duration="0.2"/);
  assert.match(html, /id="studio-02-metric-studio-caption-0"[^>]+data-start="0" data-duration="0.3"/);
});

test('export rejects symlink escapes through output directories and existing generated files', async () => {
  for (const target of ['compositions', 'assets/brand', 'assets/brand/fonts', 'assets/vendor', 'compositions/studio-01-intro.html', 'assets/brand/fonts/Geist-variable.woff2', 'assets/vendor/gsap.min.js', 'index.html', 'timeline.json']) {
    const fixture = await mkdtemp(join(tmpdir(), 'motion-render-symlink-'));
    try {
      const projectDir = join(fixture, 'project'), external = join(fixture, 'external');
      await mkdir(projectDir); await mkdir(external);
      const isDirectory = !target.includes('.') && !target.endsWith('woff2');
      const destination = isDirectory ? external : join(external, 'sentinel');
      if (!isDirectory) await writeFile(destination, 'must remain intact');
      await mkdir(resolve(projectDir, target, '..'), { recursive: true });
      await symlink(destination, join(projectDir, target));
      await assert.rejects(writeComposition({ root, projectDir, episode, captions, styleId: 'noticias-liquid-glass' }), /symlink|simbólico|ruta.*segura/i, target);
      if (!isDirectory) assert.equal(await readFile(destination, 'utf8'), 'must remain intact');
      else assert.deepEqual(await readdir(external), []);
    } finally { await rm(fixture, { recursive: true, force: true }); }
  }
});

test('export rejects symlinks inside copied style assets and local audio', async () => {
  const fixture = await mkdtemp(join(tmpdir(), 'motion-render-source-link-'));
  try {
    const sourceRoot = join(fixture, 'source'), projectDir = join(fixture, 'project');
    const fontDir = join(sourceRoot, 'styles/noticias-liquid-glass/assets/fonts');
    await mkdir(fontDir, { recursive: true }); await mkdir(projectDir);
    await writeFile(join(fixture, 'external-font'), 'external');
    await symlink(join(fixture, 'external-font'), join(fontDir, 'Geist-variable.woff2'));
    await assert.rejects(writeComposition({ root: sourceRoot, projectDir, episode, captions, styleId: 'noticias-liquid-glass' }), /symlink|simbólico|ruta.*segura/i);
    await rm(fontDir, { recursive: true });
    await symlink(fixture, fontDir);
    await assert.rejects(writeComposition({ root: sourceRoot, projectDir, episode, captions, styleId: 'noticias-liquid-glass' }), /symlink|simbólico|ruta.*segura/i);
    await rm(fontDir); await mkdir(fontDir);
    const vendorDir = join(sourceRoot, 'videos/noticias-ia-2026-11-16/assets/vendor');
    await mkdir(vendorDir, { recursive: true });
    await symlink(join(fixture, 'external-font'), join(vendorDir, 'gsap.min.js'));
    await assert.rejects(writeComposition({ root: sourceRoot, projectDir, episode, captions, styleId: 'noticias-liquid-glass' }), /symlink|simbólico|ruta.*segura/i);
    await mkdir(join(projectDir, 'assets/vo'), { recursive: true });
    await symlink(join(fixture, 'external-font'), join(projectDir, 'assets/vo/narracion.wav'));
    await assert.rejects(writeComposition({ root, projectDir, episode, captions, styleId: 'noticias-liquid-glass' }), /symlink|simbólico|ruta.*segura/i);
  } finally { await rm(fixture, { recursive: true, force: true }); }
});

test('headline edits appear in intro/outro and preview reports concrete text overflow', () => {
  const edited = structuredClone(episode);
  delete edited.scenes[0].titleLines;
  edited.scenes[0].headline = 'Apertura editada <hoy>';
  edited.scenes.at(-1).headline = 'Cierre editado';
  const html = preview({ episode: edited });
  assert.match(html, /Apertura editada &lt;hoy&gt;/);
  assert.match(html, /Cierre editado/);
  assert.match(html, /studio:layout/);
  assert.match(html, /getBoundingClientRect/);
  assert.match(html, /getClientRects/);
});

test('legacy null style works and new previews use the shared runtime before local assets exist', async () => {
  const html = preview({ styleId: null, projectId: 'nuevo-sin-assets' });
  assert.match(html, /class="studio-canvas legacy"/);
  assert.match(html, /<script src="\/files\/runtime\/gsap.min.js"><\/script>/);
  assert.doesNotMatch(html, /\/files\/videos\/nuevo-sin-assets\/assets\/vendor/);
  const projectDir = await mkdtemp(join(tmpdir(), 'motion-render-legacy-'));
  try {
    const result = await writeComposition({ root, projectDir, episode, captions, styleId: null });
    assert.equal(result.styleId, 'el-frontend');
    assert.match(await readFile(join(projectDir, 'index.html'), 'utf8'), /class="studio-canvas legacy"/);
  } finally { await rm(projectDir, { recursive: true, force: true }); }
});
