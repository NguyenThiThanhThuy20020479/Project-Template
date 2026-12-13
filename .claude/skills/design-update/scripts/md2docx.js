// Markdown (subset) -> .docx. Usage: node md2docx.js input.md output.docx [--accent RRGGBB]
// Supports: # title, ## / ### / #### headings, "- " bullets (2 levels, 2-space indent), "1. " numbered lists,
// | tables |, **bold**, `inline code`, ``` code blocks ```, "> " notes.
// The line right after the title (e.g. "Phiên bản 1.0 · …") is styled as muted metadata; a TOC follows it.
const fs = require('fs');
let docx; try { docx = require('docx'); } catch (e) { console.error("Missing 'docx'. Run: npm install docx"); process.exit(1); }
const { Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle, LevelFormat, AlignmentType, Footer, PageNumber, TableOfContents } = docx;
const args = process.argv.slice(2); const ai = args.indexOf('--accent');
const accent = ai >= 0 ? args.splice(ai, 2)[1].replace('#', '') : 'C8102E';
const [inp, out] = args; if (!inp || !out) { console.error('Usage: node md2docx.js input.md output.docx [--accent RRGGBB]'); process.exit(1); }
const lines = fs.readFileSync(inp, 'utf8').split('\n');
const RED = accent, FONT = 'Arial';
const MONO = 'Consolas';
const runs = (t, base = {}) => t.split(/(\*\*[^*]+\*\*|`[^`]+`)/).filter(Boolean).map((p) =>
  p.startsWith('**') ? new TextRun({ ...base, text: p.slice(2, -2), bold: true })
  : (p.startsWith('`') && p.length > 1) ? new TextRun({ ...base, text: p.slice(1, -1), font: MONO, color: base.color || '8A1538', shading: base.color ? undefined : { type: ShadingType.CLEAR, color: 'auto', fill: 'F2F2F4' } })
  : new TextRun({ ...base, text: p }));
let numSeq = 0, inNum = false; // danh sách số mới (sau tiêu đề / đoạn văn / bảng) bắt đầu lại từ 1; khối code, gạch đầu dòng không ngắt
const W = 9638; // A4 minus 2cm margins each side ≈ 9638 dxa
const border = { style: BorderStyle.SINGLE, size: 4, color: 'D9D9DE' };
const borders = { top: border, bottom: border, left: border, right: border };
function table(rows) {
  const n = rows[0].length;
  const lens = rows[0].map((_, i) => Math.max(...rows.map((r) => (r[i] || '').length)));
  const tot = lens.reduce((a, b) => a + Math.max(b, 8), 0);
  let cols = lens.map((l) => Math.floor(W * Math.max(l, 8) / tot)); cols[n - 1] += W - cols.reduce((a, b) => a + b, 0);
  return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: cols, rows: rows.map((r, ri) => new TableRow({ cantSplit: true, tableHeader: ri === 0, children: r.map((c, ci) => new TableCell({ borders, width: { size: cols[ci], type: WidthType.DXA }, margins: { top: 60, bottom: 60, left: 100, right: 100 },
    shading: ri === 0 ? { fill: '1A0406', type: ShadingType.CLEAR, color: 'auto' } : (ri % 2 === 0 ? { fill: 'F7F3F4', type: ShadingType.CLEAR, color: 'auto' } : undefined),
    children: [new Paragraph({ children: runs(c, ri === 0 ? { bold: true, color: 'FFFFFF', size: 19 } : { size: 19 }) })] })) })) });
}
const kids = []; let i = 0;
while (i < lines.length) {
  const l = lines[i];
  if (l.startsWith('```')) {
    const code = []; i++;
    while (i < lines.length && !lines[i].startsWith('```')) code.push(lines[i++]);
    i++;
    const cb = { style: BorderStyle.SINGLE, size: 4, color: 'D9D9DE' };
    kids.push(new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [W], rows: [new TableRow({ cantSplit: code.length < 25, children: [new TableCell({
      borders: { top: cb, bottom: cb, left: { style: BorderStyle.SINGLE, size: 18, color: RED }, right: cb }, width: { size: W, type: WidthType.DXA },
      shading: { fill: 'F5F5F7', type: ShadingType.CLEAR, color: 'auto' }, margins: { top: 80, bottom: 80, left: 160, right: 120 },
      children: code.map((c) => new Paragraph({ spacing: { after: 0, line: 260 }, children: [new TextRun({ text: c || ' ', font: MONO, size: 18 })] })) })] })] }));
    kids.push(new Paragraph({ spacing: { after: 60 }, children: [] })); continue;
  }
  if (!l.trim()) { i++; continue; }
  if (l.startsWith('# ')) { inNum = false; kids.push(new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun(l.slice(2))] })); i++; continue; }
  if (l.startsWith('## ')) { inNum = false; kids.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(l.slice(3))] })); i++; continue; }
  if (l.startsWith('#### ')) { inNum = false; kids.push(new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(l.slice(5))] })); i++; continue; }
  if (l.startsWith('> ')) { kids.push(new Paragraph({ indent: { left: 300 }, border: { left: { style: BorderStyle.SINGLE, size: 18, color: RED, space: 8 } }, children: runs(l.slice(2), { color: '4A4A55', italics: true }) })); i++; continue; }
  if (l.startsWith('### ')) { inNum = false; kids.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(l.slice(4))] })); i++; continue; }
  if (l.startsWith('|')) { inNum = false;
    const rows = [];
    while (i < lines.length && lines[i].startsWith('|')) { if (!/^\|[-| ]+\|$/.test(lines[i])) rows.push(lines[i].slice(1, -1).split('|').map((c) => c.trim())); i++; }
    kids.push(table(rows)); kids.push(new Paragraph({ spacing: { after: 60 }, children: [] })); continue;
  }
  const m = l.match(/^(\s*)- (.*)$/);
  const nm = l.match(/^(\s*)\d+\. (.*)$/);
  if (nm) {
    if (!inNum) { numSeq++; inNum = true; }
    kids.push(new Paragraph({ numbering: { reference: 'n', level: 0, instance: numSeq }, children: runs(nm[2]) })); i++; continue;
  }
  if (m) { kids.push(new Paragraph({ numbering: { reference: 'b', level: Math.min(1, Math.floor(m[1].length / 2)) }, children: runs(m[2]) })); i++; continue; }
  inNum = false;
  const isMeta = kids.length === 1;
  kids.push(new Paragraph({ children: runs(l, isMeta ? { color: '6B6B75', size: 20 } : {}) })); i++;
}
// insert TOC after meta line (index 2)
kids.splice(2, 0, new Paragraph({ spacing: { before: 240 }, children: [new TextRun({ text: 'Mục lục', bold: true, size: 26, font: FONT })] }), new TableOfContents('Mục lục', { hyperlink: true, headingStyleRange: '1-2' }));
const doc = new Document({
  creator: 'design-to-handoff', title: (lines.find((x) => x.startsWith('# ')) || '# Document').slice(2),
  styles: { default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [
      { id: 'Title', name: 'Title', basedOn: 'Normal', run: { font: FONT, size: 40, bold: true, color: RED }, paragraph: { spacing: { before: 0, after: 160, line: 460, lineRule: 'atLeast' }, keepNext: true } },
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 30, bold: true, color: '1A0406' }, paragraph: { spacing: { before: 360, after: 120 }, keepNext: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 25, bold: true, color: RED }, paragraph: { spacing: { before: 240, after: 80 }, keepNext: true, outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 22, bold: true, color: '1A0406' }, paragraph: { spacing: { before: 180, after: 60 }, keepNext: true, outlineLevel: 2 } },
      { id: 'Normal', name: 'Normal', run: { font: FONT, size: 22 }, paragraph: { spacing: { after: 100, line: 300 } } }] },
  numbering: { config: [{ reference: 'n', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 400, hanging: 300 }, spacing: { after: 60 } } } }] }, { reference: 'b', levels: [
    { level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 400, hanging: 260 }, spacing: { after: 60 } } } },
    { level: 1, format: LevelFormat.BULLET, text: '–', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 800, hanging: 260 }, spacing: { after: 40 } } } }] }] },
  features: { updateFields: true },
  sections: [{ properties: { page: { margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: (lines.find((x) => x.startsWith('# ')) || '# ').slice(2).split(' — ')[0] + ' · Trang ', size: 18, color: '6B6B75' }), new TextRun({ children: [PageNumber.CURRENT], size: 18, color: '6B6B75' })] })] }) },
    children: kids }]
});
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(out, b); console.log('wrote', out); });
