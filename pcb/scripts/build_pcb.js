// ogm11-Kagutuchi: placement.json から EasyEDA Standard の PCB ソースを組み立てる。
// 部品フットプリントは JLCEDA/EasyEDA Official Library（https://lceda.cn/ , https://easyeda.com）のもの。
// ブラウザ（EasyEDA エディタ）でも Node でも動く。build(placement, jupiterDoc, apiPkgs) が PCB ソースを返す。
(function (root) {
  const MM = 1 / 0.254;          // mm → EasyEDA 単位（10mil）
  const BX = 4000, BY = 3000;    // 基板左上の位置
  const SWAP = { '1': '2', '2': '1', '3': '4', '4': '3', '5': '6', '6': '5', '7': '8', '8': '7', '13': '14', '14': '13' };
  let gidN = 0;
  const gid = () => 'gge' + (900000 + (++gidN));
  const r4 = v => Math.round(v * 10000) / 10000;
  const isId = s => /^(gge|rep)[0-9A-Za-z_]+$/.test(s);

  function makeXf(ox, oy, tx, ty, theta, flip) {
    const t = theta * Math.PI / 180, c = Math.round(Math.cos(t) * 1e9) / 1e9, s = Math.round(Math.sin(t) * 1e9) / 1e9;
    const pt = (x, y) => {
      let lx = x - ox, ly = y - oy;
      if (flip) lx = -lx;
      return [r4(tx + lx * c - ly * s), r4(ty + lx * s + ly * c)];
    };
    const rot = r => { r = +r || 0; return (((flip ? -r : r) - theta) % 360 + 360) % 360; };
    const lay = l => (flip && SWAP[l]) ? SWAP[l] : l;
    const pts = str => {
      const a = String(str).trim().split(/[\s,]+/).filter(v => v !== '').map(Number);
      const o = [];
      for (let i = 0; i + 1 < a.length; i += 2) o.push(...pt(a[i], a[i + 1]));
      return o.join(' ');
    };
    const path = d => {
      const tok = String(d).match(/[A-Za-z]|-?\d*\.?\d+(?:e[-+]?\d+)?/g) || [];
      const out = []; let i = 0, cmd = '';
      const num = () => Number(tok[i++]);
      while (i < tok.length) {
        if (/[A-Za-z]/.test(tok[i])) { cmd = tok[i++]; out.push(cmd); if (cmd === 'Z' || cmd === 'z') continue; }
        if (cmd === 'M' || cmd === 'L') { out.push(...pt(num(), num())); }
        else if (cmd === 'C') { for (let k = 0; k < 3; k++) out.push(...pt(num(), num())); }
        else if (cmd === 'A') {
          const rx = num(), ry = num(), xr = num(), la = num(), sw = num(), x = num(), y = num();
          out.push(rx, ry, r4(((flip ? -xr : xr) + theta) % 360), la, flip ? 1 - sw : sw, ...pt(x, y));
        } else if (cmd === 'Z' || cmd === 'z') { /* none */ }
        else { out.push(tok[i++]); }
      }
      return out.join(' ');
    };
    return { pt, rot, lay, pts, path };
  }

  // テンプレートの LIB 文字列を変換する
  function place(libStr, p, ref) {
    const parts = libStr.split('#@$');
    const h = parts[0].split('~');
    const ox = +h[1], oy = +h[2];
    const tx = BX + p.x * MM, ty = BY + p.y * MM;
    const srcLayer = h[7] || '1';
    const flip = p.layer !== srcLayer && (p.layer === '2' || p.layer === '1') && srcLayer !== '11';
    const X = makeXf(ox, oy, tx, ty, p.theta || 0, flip);
    const out = [];
    for (const s of parts.slice(1)) {
      const f = s.split('~');
      const T = f[0];
      if (T === 'SVGNODE') continue;
      if (T === 'PAD') {
        [f[2], f[3]] = X.pt(+f[2], +f[3]); f[6] = X.lay(f[6]);
        const net = (p.nets && p.nets[f[8]]) || '';
        f[7] = net;
        if (f[10]) f[10] = X.pts(f[10]);
        f[11] = String(X.rot(f[11]));
        if (f[14]) f[14] = X.pts(f[14]);
        if (f[19] && f[19].includes(',')) { const [a, b] = f[19].split(',').map(Number); f[19] = X.pt(a, b).join(','); }
      } else if (T === 'TRACK') { f[2] = X.lay(f[2]); f[4] = X.pts(f[4]); f[3] = ''; }
      else if (T === 'CIRCLE') { [f[1], f[2]] = X.pt(+f[1], +f[2]); f[5] = X.lay(f[5]); }
      else if (T === 'ARC') { f[2] = X.lay(f[2]); f[4] = X.path(f[4]); f[5] = ''; f[3] = ''; }
      else if (T === 'SOLIDREGION') { f[1] = X.lay(f[1]); f[3] = X.path(f[3]); f[2] = ''; }
      else if (T === 'TEXT') {
        [f[2], f[3]] = X.pt(+f[2], +f[3]); f[5] = String(X.rot(f[5]));
        if (flip) f[6] = f[6] === '1' ? '0' : '1';
        f[7] = X.lay(f[7]);
        if (f[1] === 'P') { f[10] = ref; f[11] = ''; } else { f[11] = X.path(f[11]); }
      }
      else if (T === 'HOLE' || T === 'VIA') { [f[1], f[2]] = X.pt(+f[1], +f[2]); if (T === 'VIA') f[4] = ''; }
      else continue; // RECT など未対応の図形は捨てる
      for (let k = 1; k < f.length; k++) if (isId(f[k])) f[k] = gid();
      out.push(f.join('~'));
    }
    if (!out.some(s => s.startsWith('TEXT~P~'))) {
      const [x, y] = X.pt(ox, oy - 4 * MM);
      out.push(['TEXT', 'P', x, y, 0.6, 0, p.layer === '2' ? 1 : 0, p.layer === '2' ? '4' : '3', '', 4.5, ref, '', '', gid(), '', 0].join('~'));
    }
    const head = ['LIB', r4(tx), r4(ty), p.attrs, String(X.rot(h[4])), '', gid(), p.layer, h[8] || '', h[9] || '', '0', '', 'yes', '', ''];
    return [head.join('~'), ...out].join('#@$');
  }

  function build(placement, jdoc, apiPkgs) {
    // テンプレート
    const jlib = {};
    for (const s of jdoc.shape) {
      if (!s.startsWith('LIB~')) continue;
      const m = s.match(/#@\$TEXT~P~(?:[^~]*~){8}([^~]*)~/);
      if (m) jlib[m[1]] = s;
    }
    const tpl = src => {
      const [kind, key] = src.split(':');
      if (kind === 'jupiter') { if (!jlib[key]) throw new Error('no jupiter ' + key); return jlib[key]; }
      const pk = apiPkgs[key]; if (!pk) throw new Error('no api ' + key);
      const hd = pk.head;
      return [['LIB', hd.x, hd.y, '', '0', '', 'x', '1', pk.uuid, hd.utime || '', '0', '', 'yes', '', ''].join('~'), ...pk.shape].join('#@$');
    };
    const shapes = [];
    for (const [ref, p] of Object.entries(placement.parts)) shapes.push(place(tpl(p.src), p, ref));
    // 外形
    const W = placement.board.w * MM, H = placement.board.h * MM;
    // アンテナ部の切り欠き（board.notch = [x0, x1, y0]：x0〜x1、y0〜手前の縁）
    const n = placement.board.notch;
    const poly = n ? [[0, 0], [W, 0], [W, H], [n[1] * MM, H], [n[1] * MM, n[2] * MM], [n[0] * MM, n[2] * MM], [n[0] * MM, H], [0, H], [0, 0]]
                   : [[0, 0], [W, 0], [W, H], [0, H], [0, 0]];
    const c = poly.map(([x, y]) => `${r4(BX + x)} ${r4(BY + y)}`).join(' ');
    shapes.push(`TRACK~1~10~~${c}~${gid()}~0`);
    for (const [x, y] of Object.values(placement.keys || {})) // スイッチ中央の軸穴 φ5mm
      shapes.push(`HOLE~${r4(BX + x * MM)}~${r4(BY + y * MM)}~${r4(2.5 * MM)}~${gid()}~0`);
    for (const [x, y] of placement.holes) shapes.push(`HOLE~${r4(BX + x * MM)}~${r4(BY + y * MM)}~${r4(placement.hole_d / 2 * MM)}~${gid()}~0`);
    const doc = JSON.parse(JSON.stringify(jdoc));
    doc.shape = shapes;
    return doc;
  }
  const api = { build, place, makeXf };
  if (typeof module !== 'undefined') module.exports = api; else root.KagutuchiPCB = api;
})(typeof window !== 'undefined' ? window : globalThis);
