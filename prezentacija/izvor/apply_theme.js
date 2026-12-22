// Upisuje boje i fontove teme u theme1.xml napravljenog .pptx fajla (koristi ga napravi.js).
// jszip stiže uz pptxgenjs.
const fs = require("fs");
const JSZip = require("jszip");
async function applyTheme(file, t) {
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  const p = "ppt/theme/theme1.xml";
  let x = await zip.file(p).async("string");
  const keys = ["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"];
  const clr = `<a:clrScheme name="${t.name}">` + keys.map((k) => `<a:${k}><a:srgbClr val="${t.colors[k]}"/></a:${k}>`).join("") + "</a:clrScheme>";
  x = x.replace(/(<a:theme [^>]*name=")[^"]*"/, `$1${t.name}"`);
  x = x.replace(/<a:clrScheme[\s\S]*?<\/a:clrScheme>/, clr);
  x = x.replace(/<a:fontScheme name="[^"]*">/, `<a:fontScheme name="${t.name}">`);
  x = x.replace(/(<a:majorFont><a:latin typeface=")[^"]*"/, `$1${t.headFontFace}"`);
  x = x.replace(/(<a:minorFont><a:latin typeface=")[^"]*"/, `$1${t.bodyFontFace}"`);
  zip.file(p, x);
  // pptxgenjs u okviru slajda za znakove nabrajanja stavlja Arial; i oni idu u font teme.
  for (const f of Object.keys(zip.files).filter((n) => /^ppt\/slideMasters\/slideMaster\d+\.xml$/.test(n))) {
    const m = await zip.file(f).async("string");
    zip.file(f, m.replace(/typeface="Arial"/g, `typeface="${t.bodyFontFace}"`));
  }
  fs.writeFileSync(file, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
}
module.exports = { applyTheme };
