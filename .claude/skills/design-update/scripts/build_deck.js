// Build a dark, brand-tinted 16:9 deck from deck.json (see references/deck-spec.md).
// Usage: node build_deck.js deck.json output.pptx
const fs = require('fs'); const path = require('path');
let pptxgen; try { pptxgen = require('pptxgenjs'); } catch (e) { console.error("Missing 'pptxgenjs'. Run: npm install pptxgenjs"); process.exit(1); }
const [specPath, OUT] = process.argv.slice(2);
if (!specPath || !OUT) { console.error('Usage: node build_deck.js deck.json output.pptx'); process.exit(1); }
const spec = JSON.parse(fs.readFileSync(specPath, 'utf8')); const base = path.dirname(path.resolve(specPath));
const P = (p) => (p ? path.resolve(base, p) : p);
const T = { accent: 'F2142E', accent2: 'FF3B52', accent3: 'A00A22', dark: '1A0406', card: '2A2A33', muted: 'CFCFD6', white: 'FFFFFF', ...(spec.theme || {}) };
const BG = P(spec.backgrounds || '.'); const HEAD = 'Arial', BODY = 'Calibri';

const sizeOf = (f) => { const b = fs.readFileSync(f); if (b[0] === 0x89) return [b.readUInt32BE(16), b.readUInt32BE(20)];
  let i = 2; while (i < b.length) { const m = b[i + 1], L = b.readUInt16BE(i + 2); if (m >= 0xC0 && m <= 0xC3) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)]; i += 2 + L; } throw new Error('unknown image ' + f); };

const pres = new pptxgen(); pres.layout = 'LAYOUT_16x9'; pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };
pres.title = spec.title || 'Deck';
const TITLE_PH = { name: 'title', type: 'title', x: 0.5, y: 0.3, w: 9.0, h: 0.7, fontSize: 30, bold: true, color: T.white, valign: 'middle', align: 'left', margin: 0, fontFace: HEAD };
pres.defineSlideMaster({ title: 'TITLE', background: { path: BG + '/bg_title.png' }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 1.6, w: 5.2, h: 1.3, fontSize: 44, bold: true, color: T.white, valign: 'bottom', align: 'left', margin: 0, fontFace: HEAD }, text: '' } },
  { placeholder: { options: { name: 'body', type: 'body', x: 0.6, y: 3.0, w: 5.0, h: 1.0, fontSize: 18, color: T.muted, valign: 'top', margin: 0 }, text: '' } }] });
pres.defineSlideMaster({ title: 'CONTENT', background: { path: BG + '/bg_content.png' }, objects: [
  { placeholder: { options: { ...TITLE_PH }, text: '' } },
  { text: { text: spec.footer || '', options: { x: 0.5, y: 5.2, w: 6, h: 0.3, fontSize: 10, color: T.muted, margin: 0 } } }],
  slideNumber: { x: 9.0, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: T.muted, align: 'right' } });
pres.defineSlideMaster({ title: 'CLOSING', background: { path: BG + '/bg_title.png' }, objects: [{ placeholder: { options: { ...TITLE_PH }, text: '' } }] });

const txt = (s, t, o) => s.addText(t, { margin: 0, isTextBox: true, ...o });
const card = (s, x, y, w, h, fill = T.card, transp = 35, name = 'card') => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill, transparency: transp }, line: { color: 'FFFFFF', transparency: 85, width: 0.75 }, objectName: name });
const badge = (s, x, y, n, fill = T.accent, d = 0.42) => { s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: 'FFFFFF', width: 1.25 }, objectName: 'badge ' + n });
  txt(s, String(n), { x, y, w: d, h: d, align: 'center', valign: 'middle', fontSize: 14, bold: true, color: T.white }); };
const kicker = (s, t, x, y, w) => txt(s, t, { x, y, w, h: 0.3, fontSize: 11, bold: true, color: T.accent2, charSpacing: 2 });
const bullets = (items, o = {}) => items.map((t, i) => ({ text: String(t).replace(/\*\*/g, ''), options: { bullet: { indent: 14 }, breakLine: i < items.length - 1, paraSpaceAfter: 6, color: T.white, fontSize: 14, ...o } }));
const twoLine = (h, d, hs = 16, ds = 12) => [{ text: h, options: { bold: true, fontSize: hs, breakLine: true, color: T.white } }, { text: d || '', options: { fontSize: ds, color: T.muted } }];
const shot = (s, file, x, y, maxW, maxH) => { const [iw, ih] = sizeOf(file); const a = iw / ih; let w = maxW, h = w / a; if (h > maxH) { h = maxH; w = h * a; }
  s.addImage({ path: file, x, y, w, h, altText: 'Ảnh chụp màn hình', shadow: { type: 'outer', color: '000000', blur: 12, offset: 4, angle: 90, opacity: 0.6 } }); return { w, h }; };

const sections = new Set();
const slide = (master, d) => { const sec = d.section || 'Nội dung'; if (!sections.has(sec)) { pres.addSection({ title: sec }); sections.add(sec); }
  const s = pres.addSlide({ masterName: master, sectionTitle: sec }); if (d.title && master !== 'TITLE') s.addText(d.title, { placeholder: 'title' }); if (d.notes) s.addNotes(d.notes); return s; };

const R = {
  title(d) { const s = slide('TITLE', d); if (d.kicker) txt(s, d.kicker, { x: 0.6, y: 1.25, w: 5, h: 0.35, fontSize: 13, bold: true, color: T.accent2, charSpacing: 4 });
    s.addText(d.title, { placeholder: 'title' }); if (d.subtitle) s.addText(d.subtitle, { placeholder: 'body' }); if (d.image) shot(s, P(d.image), 6.0, 0.9, 3.5, 3.9); },
  stats(d) { const s = slide('CONTENT', d);
    (d.stats || []).slice(0, 3).forEach((st, i) => { const y = 1.25 + i * 1.25; card(s, 0.5, y, 4.6, 1.05, T.card, 35, 'stat');
      txt(s, String(st.value), { x: 0.7, y, w: 1.0, h: 1.05, fontSize: 48, bold: true, color: T.accent, valign: 'middle', fontFace: HEAD });
      txt(s, twoLine(st.label, st.detail), { x: 1.7, y, w: 3.3, h: 1.05, valign: 'middle' }); });
    if (d.panel) { card(s, 5.4, 1.25, 4.1, 3.55, T.dark, 20, 'panel'); kicker(s, d.panel.heading || '', 5.65, 1.45, 3.7);
      txt(s, bullets(d.panel.bullets || []), { x: 5.65, y: 1.85, w: 3.7, h: 2.8, valign: 'top' }); } },
  cards(d) { const s = slide('CONTENT', d); const list = (d.cards || []).slice(0, 5), n = list.length, gap = 0.18, w = (9.0 - gap * (n - 1)) / n;
    list.forEach((c, i) => { const x = 0.5 + i * (w + gap), on = !!c.highlight; card(s, x, 1.45, w, 2.9, on ? T.accent : T.card, on ? 0 : 40, 'card ' + c.name);
      badge(s, x + w / 2 - 0.21, 1.7, i + 1, on ? T.dark : T.accent3);
      txt(s, c.name, { x: x + 0.1, y: 2.3, w: w - 0.2, h: 0.6, fontSize: 15, bold: true, align: 'center', valign: 'middle', color: T.white });
      txt(s, c.detail || '', { x: x + 0.12, y: 2.9, w: w - 0.24, h: 0.8, fontSize: 12, align: 'center', valign: 'top', color: on ? T.white : T.muted });
      if (c.tag) txt(s, c.tag, { x: x + 0.1, y: 3.85, w: w - 0.2, h: 0.3, fontSize: 10, bold: true, align: 'center', color: on ? T.white : T.muted, charSpacing: 1 }); });
    if (d.note) txt(s, d.note, { x: 0.5, y: 4.55, w: 9, h: 0.4, fontSize: 12, color: T.muted }); },
  palette(d) { const s = slide('CONTENT', d); const sw = (d.swatches || []).slice(0, 8);
    sw.forEach((c, i) => { const x = 0.5 + i * 1.13, hex = c.hex.replace('#', '');
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.25, w: 1.0, h: 1.0, rectRadius: 0.1, fill: { color: hex }, line: { color: 'FFFFFF', transparency: 70, width: 0.75 }, objectName: 'swatch ' + hex });
      txt(s, [{ text: c.name, options: { bold: true, breakLine: true, color: T.white } }, { text: '#' + hex.toUpperCase(), options: { color: T.muted } }], { x, y: 2.32, w: 1.05, h: 0.5, fontSize: 10 }); });
    (d.boxes || []).slice(0, 2).forEach((b, i) => { const x = 0.5 + i * 4.6; card(s, x, 3.05, 4.4, 1.95, T.card, 40, 'box'); kicker(s, b.heading || '', x + 0.2, 3.2, 4);
      txt(s, bullets(b.bullets || []), { x: x + 0.2, y: 3.55, w: 4.0, h: 1.35, valign: 'top' }); }); },
  screen(d) { const s = slide('CONTENT', d); const { w } = shot(s, P(d.image), 0.5, 1.2, 5.6, 3.85); const tx = 0.5 + w + 0.35, tw = 9.5 - tx;
    if (d.kicker) kicker(s, d.kicker, tx, 1.2, tw); txt(s, bullets(d.bullets || []), { x: tx, y: 1.55, w: tw, h: 3.5, valign: 'top' }); },
  numbered(d) { const s = slide('CONTENT', d); let x0 = 0.5; if (d.image) { const { w } = shot(s, P(d.image), 0.5, 1.15, 3.0, 3.9); x0 = 0.5 + w + 0.45; }
    (d.items || []).slice(0, 4).forEach((it, i) => { const y = 1.25 + i * 0.95; badge(s, x0, y + 0.08, i + 1); txt(s, twoLine(it.heading, it.detail, 16, 13), { x: x0 + 0.6, y, w: 9.5 - x0 - 0.6, h: 0.8, valign: 'top' }); }); },
  table(d) { const s = slide('CONTENT', d); const head = (d.columns || []).map((c) => ({ text: c, options: { bold: true, color: T.white, fill: { color: T.accent3 } } }));
    const rows = (d.rows || []).map((r, ri) => r.map((c) => ({ text: String(c), options: { color: T.white, fill: { color: ri % 2 ? '24242C' : '1A1A20' } } })));
    s.addTable([head, ...rows], { x: 0.5, y: 1.2, w: 9.0, colW: d.colW, fontSize: 11, rowH: 0.37, border: { type: 'solid', color: '3A3A44', pt: 0.5 }, margin: [0.03, 0.08, 0.03, 0.08], valign: 'middle' });
    if (d.note) txt(s, d.note, { x: 0.5, y: 4.75, w: 9, h: 0.3, fontSize: 11, italic: true, color: T.muted }); },
  closing(d) { const s = slide('CLOSING', d); const items = (d.items || []).slice(0, 6), per = Math.ceil(items.length / 2);
    items.forEach((it, i) => { const col = i < per ? 0 : 1, row = col ? i - per : i, x = 0.5 + col * 4.6, y = 1.3 + row * 1.15;
      card(s, x, y, 4.35, 0.95, T.dark, 25, 'item'); badge(s, x + 0.2, y + 0.26, i + 1); txt(s, twoLine(it.heading, it.detail), { x: x + 0.8, y, w: 3.45, h: 0.95, valign: 'middle' }); }); }
};
for (const d of spec.slides || []) { const f = R[d.type]; if (!f) { console.error('Unknown slide type: ' + d.type); process.exit(1); } f(d); }
pres.writeFile({ fileName: OUT }).then(() => console.log('wrote', OUT));
