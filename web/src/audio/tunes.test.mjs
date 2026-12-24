// Checks every melody note against the printed scores, each typed here in its own key as it stands on the page.
//   node web/src/audio/tunes.test.mjs
import { TUNES, read, unroll } from './tunes.ts'
import { BELLS } from './bell-data.ts'
const STEP = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 }
const pitch = n => { const m = /^([A-G])(#|b)?(\d)$/.exec(n); return 12 * (+m[3] + 1) + STEP[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0) }
// bell keys: upper case is the octave from middle C, lower case the next
const bell = k => { const m = /^([A-Ga-g])(#)?$/.exec(k), up = m[1] === m[1].toLowerCase(); return 60 + STEP[m[1].toUpperCase()] + (m[2] ? 1 : 0) + (up ? 12 : 0) }
const parse = s => s.trim().split('\n').map(l => l.split('|').map(b => b.trim().split(/\s+/).map(t => { const [n, d] = t.split(':'); return [n, +(d ?? 1)] }))).flat(2)

// Songs of Cornell, B. F. Lent, 1906: second tenor staff, key of A (clef: middle C on the third space). Durations as printed.
const LENT_1906 = parse(`A3:1.5 B3:.5 C#4:1.5 B3:.5 | A3 F#3 F#3 E3 | B3:1.5 A3:.5 G#3 A3 | B3:3 r
A3:1.5 B3:.5 C#4:1.5 B3:.5 | A3 F#3 F#3 E3 | B3:1.5 C#4:.5 D4 G#3 | A3:3 r
C#4:1.5 C#4:.5 B3 B3 | A3:1.5 A3:.5 G#3 G#3 | F#3:1.5 F#3:.5 E3 A3 | B3:3 r
A3:1.5 B3:.5 C#4:1.5 B3:.5 | A3 F#3 F#3 E3 | B3 C#4 D4 G#3 | A3:3 r`)
// Same page, baritone and bass staves, key of A.
const BARITONE_1906 = parse(`E3:1.5 E3:.5 E3:1.5 E3:.5 | F#3 A3 A3 A3 | G#3:1.5 F#3:.5 E3 F#3 | G#3:3 r
E3:1.5 E3:.5 E3:1.5 E3:.5 | F#3 A3 A3 A3 | G#3:1.5 A3:.5 B3 E3 | E3:3 r
A3:1.5 A3:.5 G#3 G#3 | F#3:1.5 A3:.5 C#4 C#4 | A3:1.5 A3:.5 A3 A3 | G#3:3 r
E3:1.5 E3:.5 E3:1.5 E3:.5 | F#3 A3 A3 A3 | G#3 A3 B3 E3 | E3:3 r`)
const BASS_1906 = parse(`A2:1.5 A2:.5 A2:1.5 A2:.5 | D3 D3 A2 A2 | E3:1.5 E3:.5 E3 E3 | E3:3 r
A2:1.5 A2:.5 A2:1.5 A2:.5 | D3 D3 A2 A2 | E3:1.5 E3:.5 E3 E3 | A2:3 r
A3:1.5 A3:.5 E3 E3 | F#3:1.5 F#3:.5 C#3 C#3 | D3:1.5 D3:.5 A2 A2 | E3:3 r
A2:1.5 A2:.5 A2:1.5 A2:.5 | D3 D3 A2 A2 | E3 E3 E3 E3 | A2:3 r`)
// First tenor, needed for one chord only: the last.
const FINAL_1906 = ['A2', 'E3', 'A3', 'C#4']
// Cornell Songs, Hinds Hayden & Eldredge, 1915, page 1: right hand of the piano, top notes, key of A.
const HINDS_1915 = parse(`A4:1.5 B4:.5 C#5:1.5 B4:.5 | A4 F#4 F#4 E4 | B4:1.5 A4:.5 G#4 A4 | B4:3 r
A4:1.5 B4:.5 C#5:1.5 B4:.5 | A4 F#4 F#4 E4 | B4:1.5 C#5:.5 D5 G#4 | A4:3 r
C#5:1.5 C#5:.5 B4 B4 | A4:1.5 A4:.5 G#4 G#4 | F#4:1.5 F#4:.5 E4 A4 | B4:3 r
A4:1.5 B4:.5 C#5:1.5 B4:.5 | A4 F#4 F#4 E4 | B4 C#5 D5 G#4 | A4:3 r`)
// Keyboard edition, Cornell University music library: voice, key of A flat.
const LIBRARY = parse(`Ab4:1.5 Bb4:.5 C5:1.5 Bb4:.5 | Ab4 F4 F4 Eb4 | Bb4:1.5 Ab4:.5 G4 Ab4 | Bb4:3 r
Ab4:1.5 Bb4:.5 C5:1.5 Bb4:.5 | Ab4 F4 F4 Eb4 | Bb4:1.5 C5:.5 Db5 G4 | Ab4:3 r
C5:1.5 C5:.5 Bb4 Bb4 | Ab4:1.5 Ab4:.5 G4 G4 | F4:1.5 F4:.5 Eb4 Ab4 | Bb4:3 r
Ab4:1.5 Bb4:.5 C5:1.5 Bb4:.5 | Ab4 F4 F4 Eb4 | Bb4:1.5 C5:.5 Db5 G4 | Ab4:3 r`)
// Cornell Songs, 1915, pages 24 and 25: voice, key of G, three in a bar.
const EVENING_1915 = parse(`G4:.75 G4:.25 G4 A4 | B4:.75 B4:.25 B4:2 | A4:.75 B4:.25 C5 F#4 | A4:.75 G4:.25 G4 r
G4:.75 G4:.25 G4 A4 | B4:.75 B4:.25 B4:2 | A4:.75 B4:.25 C5 F#4 | A4:.75 G4:.25 G4 r
D5:.75 B4:.25 E5:1.5 D5:.5 | D5:.5 C5:.5 C5:2 | C5:.75 A4:.25 D5:1.5 C5:.5 | C5:.5 B4:.5 B4:2
G4:.75 G4:.25 G4:1.5 A4:.5 | B4:.75 B4:.25 B4:2 | A4:.75 B4:.25 C5 F#4 | A4:.75 G4:.25 G4:2`)

let bad = 0; const ok = (name, c, more = '') => { if (!c) bad++; console.log(`${c ? 'ok  ' : 'FAIL'} ${name}${more ? '  ' + more : ''}`) }
const mel = (tune, a, b) => read(tune).filter(n => n.line >= a && n.line < b)
/** Same pitches after moving the print into the key of the bells; lists the places where the lengths differ. */
function compare(name, notes, print, shift, allow = []) {
  const N = notes.map(n => [n.keys[0], n.beats, n.bar]), P = print; let pitchOk = N.length === P.length, diff = []
  const first = N[0][2]; for (let i = 0; i < Math.max(N.length, P.length); i++) { const a = N[i], b = P[i]; if (!a || !b) { pitchOk = false; break } if ((a[0] === undefined) !== (b[0] === 'r')) pitchOk = false; else if (a[0] !== undefined && bell(a[0]) - shift !== pitch(b[0])) { pitchOk = false; diff.push(`note ${i + 1}: ${a[0]} against ${b[0]}`) } if (a[1] !== b[1]) diff.push(`bar ${a[2] - first + 1}`) }
  const d = [...new Set(diff)]; ok(name, pitchOk && d.every(x => allow.includes(x)), `${N.filter(n => n[0]).length} notes` + (d.length ? `, length differs in ${d.join(', ')}` : ', lengths identical'))
}
const [alma, eve] = TUNES
for (const t of TUNES) { const bars = new Map(); for (const n of read(t)) bars.set(n.bar, (bars.get(n.bar) ?? 0) + n.beats); ok(`${t.title}: every bar is full`, [...bars.values()].every(v => Math.abs(v - t.meter) < 1e-9), `${bars.size} bars of ${t.meter}`); ok(`${t.title}: every key is a bell`, read(t).every(n => n.keys.every(k => BELLS.some(b => b.key === k)))); ok(`${t.title}: a line of words for each line`, t.words.length === t.score.length) }
for (const [v, a] of [['verse 1', 0], ['verse 2', 4]]) {
  compare(`Alma Mater ${v} = library edition (A flat)`, mel(alma, a, a + 4), LIBRARY, 4)
  compare(`Alma Mater ${v} = 1915 print (A)`, mel(alma, a, a + 4), HINDS_1915, 3, ['bar 15'])
  compare(`Alma Mater ${v} = 1906 print, second tenor (A)`, mel(alma, a, a + 4), LENT_1906, 15, ['bar 15'])
}
{ // the lower voices of verse 2 are the printed baritone and bass, nothing else
  const N = mel(alma, 4, 8); let wrong = [], used = 0
  N.forEach((n, i) => n.keys.slice(1).forEach(k => { used++; const p = bell(k) - 15; if (i >= N.length - 2 ? !FINAL_1906.map(pitch).includes(p) : ![pitch(BARITONE_1906[i][0]), pitch(BASS_1906[i][0])].includes(p)) wrong.push(`${i + 1}:${k}`) }))
  ok('Alma Mater verse 2: harmony = 1906 baritone and bass', !wrong.length, `${used} harmony strokes ${wrong.join(' ')}`)
}
for (const [v, a] of [['first time', 0], ['second time', 4]]) compare(`Evening Song ${v} = 1915 print (G)`, mel(eve, a, a + 4), EVENING_1915, 0, ['bar 13'])
for (const t of TUNES) { const u = unroll(t); ok(`${t.title}: strikes in order`, u.strikes.every((s, i) => !i || s.t >= u.strikes[i - 1].t) && u.lines.length === t.score.length, `${u.strikes.length} strokes, ${u.length.toFixed(1)} s`) }
process.exit(bad ? 1 : 0)
