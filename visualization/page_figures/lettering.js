// "one dataset to rule them all, one dataset to bind them" in English letters with an Elvish look: a
// broad pen held at 45 degrees, pointed flags, open curls and small diamonds.
//
// Units: 1 = height of a small letter. y = 0 is the line and y = -1 the top of a small letter.
// A pen stroke is [x0,y0, then cubic curves of 6 numbers or straight lines of 2 numbers].
const flag = (x, top) => [[x - .15, top + .15], [x, top]];
const foot = x => [[x, -.24], [x + .01, -.02, x + .12, -.02, x + .27, -.18]];          // upward flick at the end of a stem
const stem = (x, top) => [...flag(x, top), ...foot(x)], post = (x, top) => [...flag(x, top), [x, -.07]];
const arch = x => [[x + .04, -.50], [x + .18, -.80, x + .32, -.96, x + .47, -.92], [x + .66, -.87, x + .66, -.68, x + .66, -.52]];
const bowl = [[.74, -.84], [.54, -1.00, .10, -.94, .05, -.48], [.02, -.10, .26, .02, .42, -.08], [.58, -.18, .68, -.36, .72, -.56]];
const TALL = -1.74;
const LETTER = {   // width and strokes
  a: [.98, [bowl, stem(.74, -.92)]],
  b: [.86, [[...flag(0, TALL), [0, -.30], [.02, -.08, .14, -.03, .30, -.04], [.62, -.08, .82, -.40, .72, -.68], [.64, -.90, .44, -.96, .30, -.88], [.16, -.80, .08, -.66, .04, -.52]]]],
  d: [.98, [bowl, stem(.74, TALL)]],
  e: [.80, [[[.12, -.44], [.68, -.62], [.74, -.88, .52, -.98, .36, -.92], [.10, -.82, .00, -.52, .07, -.30], [.16, -.02, .50, .06, .80, -.22]]]],
  h: [.88, [post(0, TALL), [...arch(0), ...foot(.66)]]],
  i: [.24, [stem(0, -.90)]],
  l: [.24, [stem(0, TALL)]],
  m: [1.54, [post(0, -.90), [...arch(0), [.66, -.07]], [...arch(.66), ...foot(1.32)]]],
  n: [.88, [post(0, -.90), [...arch(0), ...foot(.66)]]],
  o: [.82, [[[.42, -.93], [.12, -.86, .00, -.60, .05, -.36], [.10, -.10, .26, -.03, .40, -.04], [.70, -.08, .84, -.38, .76, -.64], [.70, -.86, .56, -.94, .42, -.93]]]],
  r: [.62, [post(0, -.90), [[.04, -.50], [.18, -.80, .30, -.96, .46, -.90], [.58, -.78]]]],
  s: [.68, [[[.68, -.72], [.58, -.86], [.44, -1.00, .06, -.98, .10, -.70], [.16, -.48, .62, -.52, .60, -.26], [.56, .00, .20, .02, .08, -.12], [-.02, -.24]]]],
  t: [.80, [[[.32, -1.42], ...foot(.32)], [[-.06, -.86], [.76, -.86]]]],
  u: [.98, [[...flag(0, -.90), [0, -.34], [.02, -.02, .30, .00, .44, -.12], [.58, -.22, .68, -.40, .72, -.56]], stem(.74, -.92)]],
};
const TEXT = ["one dataset to rule them all", "one dataset to bind them"].map(t => t.split(" ")), GAP = .25, WORD = .86, END = .56;

/** Both phrases once, on a canvas of w x h pixels whose left and right edges meet. */
export function writing(w, h) {
  const c = document.createElement("canvas"), x = c.getContext("2d"); c.width = w; c.height = h;
  const wide = TEXT.flat().reduce((s, t) => s + [...t].reduce((a, k) => a + LETTER[k][0], 0) + GAP * (t.length - 1) + WORD, 0) + TEXT.length * (END + WORD);
  const U = w / wide, line = h / 2 + .82 * U, nib = .28 * U / 2 * Math.SQRT1_2;   // together they fill the circle
  const stroke = (s, ox) => {
    const p = [s[0]]; for (const q of s.slice(1)) { const a = p[p.length - 1], n = 24;
      for (let i = 1; i <= n; i++) { const t = i / n, u = 1 - t; p.push(q.length === 2 ? [a[0] + (q[0] - a[0]) * t, a[1] + (q[1] - a[1]) * t] : [0, 1].map(j => u * u * u * a[j] + 3 * u * u * t * q[j] + 3 * u * t * t * q[2 + j] + t * t * t * q[4 + j])); } }
    const P = p.map(q => [ox + q[0] * U, line + q[1] * U]);
    for (let i = 1; i < P.length; i++) { const [a, b] = [P[i - 1], P[i]]; x.beginPath(); x.moveTo(a[0] - nib, a[1] + nib); x.lineTo(a[0] + nib, a[1] - nib); x.lineTo(b[0] + nib, b[1] - nib); x.lineTo(b[0] - nib, b[1] + nib); x.closePath(); x.fill(); x.stroke(); }
  };
  const diamond = (px, py, r) => { x.beginPath(); for (const [i, j] of [[-r, 0], [0, -r], [r, 0], [0, r]]) x.lineTo((px + i) * U, line + (py + j) * U); x.closePath(); x.fill(); };
  x.fillStyle = x.strokeStyle = "#fff"; x.lineWidth = .045 * U; x.lineJoin = "round";
  let u = WORD / 2;
  for (const words of TEXT) {
    words.forEach((t, i) => {
      for (const k of t) {
        LETTER[k][1].forEach(s => stroke(s, u * U));
        if (k === "a") for (const [i, j] of [[0, -1.62], [-.17, -1.36], [.17, -1.36]]) diamond(u + .44 + i, j, .10);   // three small dots, only for the look
        if (k === "i") diamond(u, -1.36, .12);
        u += LETTER[k][0] + GAP;
      }
      u += WORD - GAP; if (i < words.length - 1) diamond(u - WORD / 2, -.48, .12);
    });
    for (const [i, j] of [[0, -.74], [-.22, -.48], [.22, -.48], [0, -.22]]) diamond(u + END / 2 + i, j, .12);   // four dots: end of a phrase
    u += END + WORD;
  }
  return c;
}
