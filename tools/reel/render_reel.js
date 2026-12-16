// Renders a 1080x1920 30fps frame sequence from a timeline JSON (made by build_reel.py).
// usage: node render_reel.js timeline.json frames_dir
const { chromium } = require('playwright');
const fs = require('fs');
const TL = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const OUT = process.argv[3];
const FPS = 30;

const html = `<!doctype html><html><head><style>
*{margin:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;background:#0B0F1A;font-family:'Inter',sans-serif;color:#F4F6FB}
#bg{position:absolute;inset:-200px;background-image:linear-gradient(rgba(198,244,50,.06) 2px,transparent 2px),linear-gradient(90deg,rgba(198,244,50,.06) 2px,transparent 2px);background-size:90px 90px}
#glow{position:absolute;width:1400px;height:1400px;left:-160px;top:200px;border-radius:50%;filter:blur(120px);opacity:.35}
#bar{position:absolute;left:0;top:0;height:14px;background:#C6F432}
#stage{position:absolute;left:0;right:0;top:170px;height:1180px;display:flex;align-items:center;justify-content:center;flex-direction:column}
#cap{position:absolute;left:60px;right:60px;top:1420px;text-align:center;font-weight:900;font-size:74px;line-height:1.15;text-transform:uppercase;letter-spacing:-1px}
#cap span{display:inline-block;margin:0 18px;transform-origin:center;text-shadow:0 6px 0 rgba(0,0,0,.45)}
.big{font-weight:900;font-size:132px;line-height:1.02;text-align:center;letter-spacing:-3px;padding:0 50px}
.lime{color:#C6F432}
.card{display:flex;flex-direction:column;align-items:center;justify-content:center;background:#151C2E;border:3px solid #2A3550;border-radius:28px}
.emo{font-family:'Noto Color Emoji'}
.tag{background:#C6F432;color:#0B0F1A;font-weight:900;font-size:40px;padding:12px 30px;border-radius:60px;text-transform:uppercase;letter-spacing:1px}
.mono{font-family:'JetBrains Mono',monospace}
.phone{width:940px;height:1120px;background:#F7F7F8;border-radius:48px;border:10px solid #1F2430;overflow:hidden;display:flex;flex-direction:column;color:#16181D;box-shadow:0 30px 80px rgba(0,0,0,.5)}
.ph-top{height:120px;display:flex;align-items:center;padding:0 40px;background:#FFF;border-bottom:2px solid #E4E6EB;font-weight:800;font-size:38px}
.ph-av{width:64px;height:64px;border-radius:50%;background:linear-gradient(135deg,#4F7CFF,#9B6BFF);margin-right:22px}
.ph-msgs{flex:1;padding:36px;display:flex;flex-direction:column;justify-content:flex-end;gap:28px;overflow:hidden}
.b-user{align-self:flex-end;max-width:800px;background:#2F6BFF;color:#FFF;border-radius:40px 40px 10px 40px;padding:30px 38px;font-size:50px;line-height:1.35;font-weight:600;white-space:pre-wrap}
.b-ai{align-self:flex-start;max-width:840px;background:#FFF;border:2px solid #E4E6EB;border-radius:40px 40px 40px 10px;padding:32px 38px;font-size:50px;line-height:1.4;white-space:pre-wrap}
.b-ai code{display:block;font-family:'JetBrains Mono',monospace;background:#0B0F1A;color:#C6F432;border-radius:18px;padding:26px 28px;margin:6px 0 16px;font-size:46px;white-space:pre-wrap}
.ph-in{min-height:170px;display:flex;align-items:center;padding:0 28px;background:#FFF;border-top:2px solid #E4E6EB}
.ph-box{flex:1;min-height:96px;border:2px solid #D5D8DF;border-radius:48px;padding:20px 30px;font-size:42px;line-height:1.3;color:#16181D;white-space:pre-wrap;overflow:hidden;max-height:180px}
.ph-send{width:96px;height:96px;border-radius:50%;background:#2F6BFF;margin-left:20px;display:flex;align-items:center;justify-content:center;color:#FFF;font-size:50px;font-weight:900}
.desk{position:relative;width:960px;height:1000px}
.mon{position:absolute;left:50px;top:110px;width:860px;height:560px;background:#1F2430;border-radius:28px;padding:22px;box-shadow:0 20px 60px rgba(0,0,0,.5)}
.scr{width:100%;height:100%;background:#FFF;border-radius:12px;overflow:hidden;display:grid;grid-template-columns:1.3fr 1fr;grid-auto-rows:1fr}
.cell{border:1px solid #DDE1E7;font-family:'JetBrains Mono',monospace;font-size:44px;color:#16181D;display:flex;align-items:center;justify-content:center}
.cell.h{background:#E8F5E9;font-weight:800}
.tbl{position:absolute;left:60px;top:700px;width:840px;height:40px;background:#3A2E25;border-radius:20px}
.pc{position:absolute;left:360px;top:750px;font-size:240px;font-family:'Noto Color Emoji'}
.clk{position:absolute;right:0;top:0;background:#151C2E;border:3px solid #2A3550;border-radius:24px;padding:14px 28px;font-weight:900;font-size:64px;font-variant-numeric:tabular-nums}
.notif{position:absolute;left:60px;right:60px;top:40px;background:rgba(255,255,255,.97);color:#16181D;border-radius:40px;padding:34px 40px;display:flex;align-items:center;gap:28px;box-shadow:0 30px 80px rgba(0,0,0,.6)}
.notif .ic{width:110px;height:110px;border-radius:26px;background:#FF5C8A;display:flex;align-items:center;justify-content:center;font-size:66px;font-family:'Noto Color Emoji';flex:none}
.dots span{display:inline-block;width:18px;height:18px;border-radius:50%;background:#9AA0AE;margin:0 6px}

</style></head><body><div id="bg"></div><div id="glow"></div><div id="stage"></div><div id="cap"></div><div id="bar"></div></body></html>`;

const page_js = () => {
  const TL = window.__TL;
  const st = document.getElementById('stage'), cap = document.getElementById('cap');
  const ease = x => 1 - Math.pow(1 - Math.min(Math.max(x, 0), 1), 3);
  const pop = u => u <= 0 ? 0 : (u < 0.12 ? (u / 0.12) * 1.15 : 1 + 0.15 * Math.exp(-(u - 0.12) * 18) * Math.cos((u - 0.12) * 40));
  const colors = ['#4F7CFF', '#C6F432', '#FF5C8A', '#00D1B2', '#FFB020', '#9B6BFF'];
  window.renderAt = t => {
    const T = TL.total;
    document.getElementById('bar').style.width = (100 * t / T) + '%';
    document.getElementById('bg').style.transform = `translate(${-(t * 40) % 90}px, ${-(t * 25) % 90}px)`;
    let i = TL.scenes.findIndex(s => t < s.start + s.dur); if (i < 0) i = TL.scenes.length - 1;
    const s = TL.scenes[i], u = t - s.start, d = s.data || {};
    const g = document.getElementById('glow'); g.style.background = colors[i % colors.length];
    g.style.transform = `translate(${Math.sin(t * 0.9) * 120}px, ${Math.cos(t * 0.7) * 160}px)`;
    // camera: punch on scene start + slow push + beat bump
    const beat = Math.exp(-((t % 0.6) * 14)) * 0.012;
    const chat = s.kind === 'chat';
    const sc = chat ? 1 + 0.02 * u / s.dur : 1 + 0.10 * Math.exp(-u * 9) + 0.025 * u / s.dur + beat;
    const shake = !chat && u < 0.18 ? Math.sin(u * 120) * 10 * (1 - u / 0.18) : 0;
    st.style.transform = `translate(${shake}px,0) scale(${sc})`;
    // words timing for this scene
    const W = s.words, cur = W.findIndex(w => u < w.t + w.d); const ci = cur < 0 ? W.length - 1 : cur;
    const said = k => u >= W[Math.min(k, W.length - 1)].t;
    let h = '';
    if (s.kind === 'hook' || s.kind === 'text') {
      const lines = d.lines || [s.say];
      let acc = 0;
      h = (d.emoji ? `<div class="emo" style="font-size:190px;transform:scale(${pop(u)}) rotate(${Math.sin(t*6)*8}deg)">${d.emoji}</div>` : '') +
        lines.map((ln, k) => { const at = W[Math.min(acc, W.length - 1)].t; acc += ln.split(/\s+/).length;
          const p = pop(u - at); const hl = (d.accent || [])[k];
          return `<div class="big ${hl ? 'lime' : ''}" style="opacity:${p > 0 ? 1 : 0};transform:scale(${p}) translateY(${(1 - ease((u - at) * 6)) * 60}px)">${ln}</div>`; }).join('');
    } else if (s.kind === 'grid') {
      const it = d.items, n = it.length, per = Math.max(0.08, (s.dur * 0.75) / n), cols = n <= 4 ? 2 : 3, cw = n <= 4 ? 440 : 300;
      h = `<div style="display:grid;grid-template-columns:repeat(${cols},${cw}px);gap:24px">` + it.map((x, k) => {
        const p = pop(u - k * per);
        return `<div class="card" style="height:${n > 9 ? 190 : n <= 4 ? 300 : 250}px;opacity:${p > 0 ? 1 : 0};transform:scale(${p});${k === Math.floor(u / per) ? 'border-color:#C6F432' : ''}"><div class="emo" style="font-size:96px">${x.e}</div><div style="font-weight:800;font-size:34px;margin-top:10px">${x.l}</div></div>`; }).join('') + '</div>' +
        (d.title ? `<div class="tag" style="margin-top:50px;transform:scale(${pop(u - 0.2)})">${d.title}</div>` : '');
    } else if (s.kind === 'list') {
      const it = d.items, n = it.length;
      // each item is triggered by its keyword index (k-th item at word index d.at[k]) or evenly
      const at = k => d.at ? W[Math.min(d.at[k], W.length - 1)].t : k * s.dur / n;
      let act = 0; for (let k = 0; k < n; k++) if (u >= at(k)) act = k;
      h = it.map((x, k) => { const on = u >= at(k), a = k === act; const p = pop(u - at(k));
        return `<div class="card" style="flex-direction:row;justify-content:flex-start;width:${a ? 900 : 780}px;height:${a ? 240 : 150}px;margin:14px 0;padding:0 40px;opacity:${on ? (a ? 1 : .45) : 0};transform:scale(${on ? p : 0});${a ? 'border-color:#C6F432;background:#1B2640' : ''}"><div class="emo" style="font-size:${a ? 130 : 80}px;margin-right:34px">${x.e}</div><div style="font-weight:900;font-size:${a ? 78 : 50}px">${x.l}</div></div>`; }).join('');
    } else if (s.kind === 'counter') {
      const v = Math.round(d.from + (d.to - d.from) * ease(u / (s.dur * 0.8)));
      const jit = u < s.dur * 0.8 ? (Math.random() * 6 - 3) : 0;
      h = `<div class="big lime" style="font-size:230px;font-variant-numeric:tabular-nums;transform:translateY(${jit}px) scale(${pop(u)})">${(d.prefix || '') + v.toLocaleString('en-US') + (d.suffix || '')}</div><div class="big" style="font-size:80px;margin-top:20px;transform:scale(${pop(u - 0.3)})">${d.label}</div>`;
    } else if (s.kind === 'clock') {
      const ang = u * 720;
      h = `<div style="position:relative;width:440px;height:440px;border-radius:50%;border:16px solid #C6F432;transform:scale(${pop(u)})"><div style="position:absolute;left:204px;top:50px;width:16px;height:170px;background:#F4F6FB;border-radius:8px;transform-origin:8px 170px;transform:rotate(${ang}deg)"></div><div style="position:absolute;left:204px;top:110px;width:16px;height:110px;background:#C6F432;border-radius:8px;transform-origin:8px 110px;transform:rotate(${ang / 12}deg)"></div><div style="position:absolute;left:184px;top:184px;width:40px;height:40px;border-radius:50%;background:#C6F432"></div></div>` +
        `<div class="big" style="font-size:96px;margin-top:60px;transform:scale(${pop(u - 0.25)})">${d.text}</div>` + (d.emoji ? `<div class="emo" style="font-size:120px;margin-top:20px;opacity:${u > s.dur * 0.5 ? 1 : 0};transform:scale(${pop(u - s.dur * 0.5)})">${d.emoji}</div>` : '');
    } else if (s.kind === 'stamp') {
      const k = Math.min(u / 0.15, 1), sc2 = 3 - 2 * k;
      const fs = Math.min(300, Math.floor(1000 / ([...d.text].length * 0.9)));
      h = `<div class="big lime" style="font-size:${fs}px;white-space:nowrap;transform:scale(${sc2}) rotate(-6deg);opacity:${k}">${d.text}</div>` + (d.sub ? `<div class="tag" style="margin-top:60px;font-size:54px;transform:scale(${pop(u - 0.35)})">${d.sub}</div>` : '');
    } else if (s.kind === 'compare') {
      const half = s.dur * 0.45;
      const box = (lab, txt, col, at0) => `<div class="card" style="width:900px;padding:36px 40px;margin:20px 0;align-items:flex-start;border-color:${col};opacity:${u >= at0 ? 1 : 0};transform:scale(${pop(u - at0)})"><div class="tag" style="background:${col}">${lab}</div><div class="mono" style="font-size:42px;margin-top:24px;white-space:pre-wrap;line-height:1.35">${txt.slice(0, Math.floor(ease((u - at0) * 1.2) * txt.length))}</div></div>`;
      h = box(d.badLabel || 'Before', d.bad, '#FF5C8A', 0) + box(d.goodLabel || 'After', d.good, '#C6F432', half);
    } else if (s.kind === 'type') {
      const txt = d.text, n = Math.floor(ease(u / (s.dur * 0.85)) * txt.length);
      h = (d.title ? `<div class="tag" style="margin-bottom:40px;transform:scale(${pop(u)})">${d.title}</div>` : '') + `<div class="card mono" style="width:940px;min-height:420px;padding:44px;align-items:flex-start;justify-content:flex-start;font-size:46px;line-height:1.4;white-space:pre-wrap;text-align:left">${txt.slice(0, n)}<span style="opacity:${Math.floor(t * 3) % 2};color:#C6F432">▌</span></div>`;
    } else if (s.kind === 'desk' || s.kind === 'notify' || s.kind === 'win') {
      // story scenes around one character at a desk. d: {time, cells:[16], bad:index, mood, from, text, value, label, home}
      const cells = d.cells || ['Region','Sales','West','1,200','East','950','West','800','West total','#VALUE!'];
      const win = s.kind === 'win';
      const scr = cells.map((c, k) => {
        const bad = c.startsWith('#'), flash = bad && Math.floor(t * 4) % 2;
        const res = win && k === (d.cell ?? 9);
        const txt = res ? (u > 0.25 ? d.value : '') : c;
        return `<div class="cell ${k < 2 ? 'h' : ''}" style="${bad && !win ? `background:${flash ? '#FFD6DF' : '#FFF'};color:#D7263D;font-weight:900` : ''}${res ? `background:#C6F432;font-weight:900;transform:scale(${pop(u - 0.25)})` : ''}">${txt}</div>`; }).join('');
      const mood = win ? (u > 0.4 ? '🥳' : '😮') : (d.mood || '😩');
      const bob = Math.sin(t * 5) * 8;
      const drops = (!win && s.kind === 'desk') ? [0, 1].map(k => { const y = ((u * 260 + k * 130) % 260); return `<div class="emo" style="position:absolute;left:${560 + k * 50}px;top:${760 + y}px;font-size:64px;opacity:${1 - y / 260}">💧</div>`; }).join('') : '';
      const desk = `<div class="desk" style="${s.kind === 'notify' ? 'filter:brightness(.45) blur(2px)' : ''}"><div class="clk" style="${!win ? `color:${Math.floor(t * 2) % 2 ? '#FF5C8A' : '#F4F6FB'}` : 'color:#C6F432'}">${d.time || '6:00 PM'}</div>` +
        `<div class="mon" style="transform:translateY(${s.kind === 'desk' ? (1 - ease(u * 4)) * 80 : 0}px)"><div class="scr">${scr}</div></div><div class="tbl"></div>` +
        `<div class="pc" style="transform:translateY(${bob}px) scale(${win ? pop(u) : 1})">${mood}</div>${drops}` +
        (win && u > 0.4 ? [...'🎉✨💚✨🎉'].map((e, k) => `<div class="emo" style="position:absolute;left:${80 + k * 190}px;top:${-40 + ease((u - 0.4) * 2) * (300 + (k % 2) * 120)}px;font-size:90px;transform:rotate(${u * 200 * (k % 2 ? 1 : -1)}deg)">${e}</div>`).join('') : '') + '</div>';
      h = desk;
      if (s.kind === 'notify') {
        const y = (1 - ease(u * 5)) * -400, shk = u > 0.2 && u < 0.6 ? Math.sin(u * 90) * 14 : 0;
        h = `<div style="position:relative">${desk}<div class="notif" style="transform:translate(${shk}px,${y}px)"><div class="ic">${d.icon || '💬'}</div><div><div style="font-weight:900;font-size:40px">${d.from || 'Boss'}</div><div style="font-size:46px;line-height:1.25;margin-top:6px">${d.text}</div></div></div></div>`;
      }
    } else if (s.kind === 'chat') {
      // realistic chat demo. d: {title, app, prompt, answer, phase:'ask'|'answer'}
      const esc = x => x.replace(/&/g,'&amp;').replace(/</g,'&lt;');
      const fmt = x => esc(x).replace(/`([^`]+)`/g, '<code>$1</code>');
      let msgs = '', box = '', sendSc = 1;
      if (d.phase === 'ask') {
        const p = ease(u / (s.dur * 0.7)), n = Math.floor(p * d.prompt.length);
        const sent = u > s.dur * 0.8;
        box = sent ? '<span style="color:#9AA0AE">Message</span>' : esc(d.prompt.slice(0, n)) + `<span style="opacity:${Math.floor(t * 3) % 2};color:#2F6BFF">|</span>`;
        sendSc = u > s.dur * 0.7 && !sent ? 1 + 0.15 * Math.sin((u - s.dur * 0.7) * 30) : 1;
        if (sent) msgs = `<div class="b-user" style="transform:scale(${pop(u - s.dur * 0.8)});transform-origin:right bottom">${esc(d.prompt)}</div>`;
      } else {
        msgs = `<div class="b-user">${esc(d.prompt)}</div>`;
        const t0 = 0.35;
        if (u < t0) msgs += `<div class="b-ai dots">${[0,1,2].map(k => `<span style="transform:translateY(${Math.sin(u * 14 - k) * 8}px)"></span>`).join('')}</div>`;
        else {
          const toks = d.answer.split(/(\s+)/), n = Math.ceil(ease((u - t0) / (s.dur * 0.6)) * toks.length);
          let part = toks.slice(0, n).join('');
          if ((part.match(/`/g) || []).length % 2) part += '`';
          msgs += `<div class="b-ai">${fmt(part)}</div>`;
        }
        box = '<span style="color:#9AA0AE">Message</span>';
      }
      h = (d.title ? `<div class="tag" style="margin-bottom:34px">${d.title}</div>` : '') +
        `<div class="phone"><div class="ph-top"><div class="ph-av"></div>${d.app || 'AI Assistant'}</div><div class="ph-msgs">${msgs}</div>` +
        `<div class="ph-in"><div class="ph-box">${box}</div><div class="ph-send" style="transform:scale(${sendSc})">↑</div></div></div>`;
    } else if (s.kind === 'cta') {
      const pulse = 1 + 0.06 * Math.sin(u * 10);
      h = `<div class="big" style="font-size:104px;transform:scale(${pop(u)})">${d.text}</div><div class="tag" style="margin-top:70px;font-size:70px;padding:26px 70px;transform:scale(${pop(u - 0.3) * pulse})">${d.button || 'Follow'}</div><div class="emo" style="font-size:130px;margin-top:40px;transform:translateY(${Math.sin(u * 8) * 20}px)">👆</div>`;
    }
    st.innerHTML = h;
    // karaoke captions: a window of 4 words
    const a0 = Math.floor(ci / 4) * 4;
    cap.innerHTML = W.slice(a0, a0 + 4).map((w, k) => { const j = a0 + k, on = j === ci, done = u >= w.t;
      return `<span style="color:${on ? '#C6F432' : (done ? '#F4F6FB' : 'rgba(244,246,251,.35)')};transform:scale(${on ? 1.12 : 1})">${w.w}</span>`; }).join('');
  };
};

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.setContent(html);
  await p.evaluate(tl => { window.__TL = tl; }, TL);
  await p.evaluate(page_js);
  await p.evaluate(() => document.fonts.ready);
  // deterministic random for counter jitter
  await p.evaluate(() => { let s = 7; Math.random = () => (s = (s * 16807) % 2147483647) / 2147483647; });
  const N = Math.ceil(TL.total * FPS);
  for (let f = 0; f < N; f++) {
    await p.evaluate(t => window.renderAt(t), f / FPS);
    await p.screenshot({ path: `${OUT}/f${String(f).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 88 });
  }
  await b.close();
  console.log('frames', N);
})();
