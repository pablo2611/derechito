// Joins picture and sound of a recording again: node film/join.mjs es|en
import { readFileSync } from 'node:fs'; import { execFileSync as run } from 'node:child_process'; const d = `film/out/real-${process.argv[2]}`, j = JSON.parse(readFileSync(`${d}/join.json`)), length = (f) => +run('ffprobe', ['-v', 'error', '-show_entries', 'stream=duration', '-of', 'csv=p=0', f]).toString().split('\n')[0];
for (const k of ['sound', 'vid', 'close', 'join']) { const t = Date.now(); let a = j[k];
  // The closing shot starts where the recording really ends, and lasts until the sound does
  if (k === 'close') { const at = length(`${d}/body.mp4`) - .6, all = length(`${d}/a.wav`); a = a.map((x) => (/xfade/.test(x) ? x.replace(/offset=[\d.]+/, `offset=${at.toFixed(3)}`).replace(/st=[\d.]+/, `st=${(all - .55).toFixed(2)}`) : x)); a[a.indexOf('-t') + 1] = (all - at).toFixed(2); }
  run('ffmpeg', ['-v', 'error', '-nostdin', '-y', ...a]); console.log(k, ((Date.now() - t) / 1000).toFixed(1) + ' s'); }
const v = length(`${d}/v.mp4`), s = length(`${d}/a.wav`); console.log('imagen', v.toFixed(2), 'sonido', s.toFixed(2)); if (Math.abs(v - s) > .3) throw Error('picture and sound differ');
