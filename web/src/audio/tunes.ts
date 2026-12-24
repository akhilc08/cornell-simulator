// The tunes, in the keys of the playing stand: C D D# E F F# G G# A A# B c c# d d# e f f# g g# a.
// The tower sounds a semitone higher. Bars stand between |, one line of the words per line.
// A note is key:beats (one beat if no number), the melody first, harmony bells joined with +.  r is a rest.
// ^1.5 after a note holds it one and a half times as long as written; the bar still counts as written.
//
// ALMA MATER. H. S. Thompson, "Annie Lisle", 1857.
//   Melody read note by note from three prints, which agree in every pitch: Songs of Cornell (B. F. Lent, 1906), Cornell Songs
//   (Hinds, Hayden & Eldredge, 1915), and the keyboard edition on the Cornell music library's site. All 52 strikes of the first
//   verse in the chimes' own recording match it, pitch and rhythm. "Hail, all hail": dotted, as the bells and the library edition
//   have it (the 1906 and 1915 prints write even quarters there, with a hold on the third).
//   Second verse: melody, baritone and bass of the 1906 four-part setting, at their printed distance. It fits the 21 bells exactly.
// EVENING SONG. "O Tannenbaum", German traditional; words by Henry Tyrrell, 1877.
//   Read from Cornell Songs, 1915, pages 24 and 25, in its own key of G and in 3/4. The chimes' own recording has the same notes bar for bar.
//   One rhythm follows the bells and not the print: "'Tis an echo" has two even quarters (print: dotted quarter, eighth).
//   Harmony is the print's, thinned to what lies on the bells, except "from the walls", where the bells play G and the print has B major.
// tunes.test.mjs checks every note against the prints.
export interface Tune { id: string; title: string; credit: string; beat: number; meter: number; score: string[]; words: string[] }

const ALMA = [
  // the melody alone, as the bells begin it
  'c:1.5 d:.5 e:1.5 d:.5 | c A A G | d:1.5 c:.5 B c | d:3 r',
  'c:1.5 d:.5 e:1.5 d:.5 | c A A G | d:1.5 e:.5 f B | c:3 r',
  'e:1.5 e:.5 d d | c:1.5 c:.5 B B | A:1.5 A:.5 G c | d:3 r',
  'c:1.5 d:.5 e:1.5 d:.5 | c A A G | d:1.5 e:.5 f B | c:3 r:1^1.6',
  // melody, baritone, bass
  'c+G+C:1.5 d+G:.5 e+G:1.5 d+G:.5 | c+A+F A+c A+c G+c+C | d+B+G:1.5 c+A:.5 B+G c+A | d+B+G:3 r',
  'c+G+C:1.5 d+G:.5 e+G:1.5 d+G:.5 | c+A+F A+c A+c G+c+C | d+B+G:1.5 e+c:.5 f+d+G B+G | c+G+C:3 r',
  'e+c:1.5 e+c:.5 d+B+G d+B | c+A:1.5 c+A:.5 B+e+E B+e | A+c+F:1.5 A+c:.5 G+c+C c | d+B+G:3 r',
  'c+G+C:1.5 d+G:.5 e+G:1.5 d+G:.5 | c+A+F A+c A+c G+c+C^1.08 | d+B+G:1.5^1.12 e+c:.5^1.2 f+d+G^1.55 B+G^1.5 | c+e+G+C:3^1.4 r',
]
const EVENING = [
  'G:.75 G:.25 G A+F# | B+G:.75 B:.25 B+D:2 | A:.75 B:.25 c F#+D | A:.75 G:.25 G r',
  'G:.75 G:.25 G A+F# | B+G:.75 B:.25 B+D:2 | A+E:.75 B+G#:.25 c F#+D | A+D:.75 G:.25 G r',
  'd+B+G:.75 B:.25 e+G#:1.5 d+E:.5 | d+G#:.5 c+A:.5 c+E:2 | c+F#:.75 A:.25 d+F#:1.5 c+D:.5 | c+F#:.5 B+G:.5 B+D:2',
  'G+E:.75 G:.25 G A+F# | B+G:.75 B:.25 B+D:2 | A+E:.75 B+G#:.25 c F#+D | A+D:.75 G:.25 G:2^1.25',
  // the second time with the voices filled in
  'G+D:.75 G:.25 G+D A+F# | B+G+D:.75 B:.25 B+D:2 | A+E:.75 B+G#:.25 c+A F#+D | A+F#+D:.75 G:.25 G+D r',
  'G+D:.75 G:.25 G+D A+F# | B+G+D:.75 B:.25 B+D:2 | A+E:.75 B+G#:.25 c+A F#+D | A+F#+D:.75 G:.25 G+D r',
  'd+B+G:.75 B+G:.25 e+B+G#:1.5 d+E:.5 | d+G#:.5 c+A:.5 c+A+E:2 | c+F#+D:.75 A+F#:.25 d+F#:1.5 c+A+D:.5 | c+F#:.5 B+G:.5 B+G+D:2',
  'G+E:.75 G:.25 G+E A+E | B+G+D:.75 B:.25 B+D:2 | A+E:.75^1.06 B+G#:.25^1.1 c+A^1.12 F#+D^1.2 | A+F#+D:.75^1.5 G:.25^1.6 G+D:2^2',
]

export const TUNES: Tune[] = [
  { id: 'alma-mater', title: 'Alma Mater', credit: 'to “Annie Lisle”, H. S. Thompson, 1857', beat: .633, meter: 4, score: ALMA,
    words: ['Far above Cayuga’s waters, with its waves of blue', 'Stands our noble Alma Mater, glorious to view', 'Lift the chorus, speed it onward, loud her praises tell', 'Hail to thee, our Alma Mater! Hail, all hail, Cornell!',
      'Far above the busy humming of the bustling town', 'Reared against the arch of heaven, looks she proudly down', 'Lift the chorus, speed it onward, loud her praises tell', 'Hail to thee, our Alma Mater! Hail, all hail, Cornell!'] },
  { id: 'evening-song', title: 'Evening Song', credit: 'to “O Tannenbaum”; words by Henry Tyrrell, 1877', beat: 1.05, meter: 3, score: EVENING,
    words: ['When the sun fades far away, in the crimson of the west', 'And the voices of the day murmur low and sink to rest', 'Music with the twilight falls o’er the dreaming lake and dell', '’Tis an echo from the walls of our own, our fair Cornell',
      'Welcome night, and welcome rest, fading music, fare thee well', 'Joy to all we love the best, love to thee, our fair Cornell', 'Music with the twilight falls o’er the dreaming lake and dell', '’Tis an echo from the walls of our own, our fair Cornell'] },
]

export interface Strike { t: number; key: string; v: number }
export interface Note { bar: number; line: number; at: number; beats: number; held: number; keys: string[] }

/** The score as notes, with the beat inside the bar. Used by the player, the console and the test. */
export function read(tune: Tune): Note[] {
  const out: Note[] = []; let bar = 0
  tune.score.forEach((text, line) => { for (const b of text.split('|')) { let at = 0; for (const tok of b.trim().split(/\s+/)) { const [a, hold] = tok.split('^'), [n, len] = a.split(':'), beats = len ? +len : 1; out.push({ bar, line, at, beats, held: beats * (hold ? +hold : 1), keys: n === 'r' ? [] : n.split('+') }); at += beats } bar++ } })
  return out
}

/** When each bell is struck, and how hard. Weight on the first beat and a little on the third; the harmony stays under the melody. */
export function unroll(tune: Tune): { strikes: Strike[]; length: number; lines: number[] } {
  const strikes: Strike[] = [], lines: number[] = []; let t = 0, seed = 1868
  const loose = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296 }                  // the same small unevenness every time
  for (const n of read(tune)) {
    if (lines.length === n.line) lines.push(t)
    const accent = n.at === 0 ? 1 : tune.meter === 4 && n.at === 2 ? .94 : n.at % 1 ? .82 : .88
    n.keys.forEach((key, i) => strikes.push({ t: t + (i ? .004 + loose() * .02 : loose() * .012), key, v: accent * (i === 0 ? .84 : key === 'C' || key === 'D' || key === 'E' || key === 'F' ? .5 : .54) * (.97 + loose() * .06) }))
    t += n.held * tune.beat
  }
  return { strikes: strikes.sort((a, b) => a.t - b.t), length: t, lines }
}
