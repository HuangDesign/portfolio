const fs = require('fs');
const path = require('path');
const http = require('http');

const PORT = process.env.CDP_PORT || 9333;
const W = 1080, H = 1080;

const arg = (k, d) => { const i = process.argv.indexOf(k); return i > -1 ? process.argv[i+1] : d; };
const htmlPath = arg('--html');
const outDir = arg('--out');
const times = arg('--times', '0').split(',').map(Number);
const prefix = arg('--prefix', 'f');

const sleep = ms => new Promise(r => setTimeout(r, ms));

async function main() {
  let version;
  for (let i = 0; i < 60; i++) {
    try { version = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json(); break; }
    catch (e) { await sleep(250); }
  }
  if (!version) throw new Error('no devtools');
  const ws = new WebSocket(version.webSocketDebuggerUrl);
  const pending = new Map(); let id = 0;
  const send = (method, params = {}, sessionId) => new Promise((res, rej) => {
    const _id = ++id; pending.set(_id, { res, rej });
    ws.send(JSON.stringify({ id: _id, method, params, ...(sessionId ? { sessionId } : {}) }));
  });
  ws.onmessage = ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) {
      const p = pending.get(m.id); pending.delete(m.id);
      m.error ? p.rej(new Error(JSON.stringify(m.error))) : p.res(m.result);
    }
  };
  await new Promise(r => ws.onopen = r);
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  await send('Page.enable', {}, sessionId);
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 2, mobile: false }, sessionId);
  await send('Page.navigate', { url: 'file://' + htmlPath }, sessionId);
  await sleep(900);
  const ready = await send('Runtime.evaluate', { expression: 'typeof setTime === "function"', returnByValue: true }, sessionId);
  const hasTime = !!(ready.result && ready.result.value);
  await send('Runtime.evaluate', { expression: 'document.body.style.background="#fff"' }, sessionId);
  for (const t of times) {
    if (hasTime) await send('Runtime.evaluate', { expression: `setTime(${t})`, returnByValue: true }, sessionId);
    const shot = await send('Page.captureScreenshot', {
      format: 'png', captureBeyondViewport: false,
      clip: { x: 0, y: 0, width: W, height: H, scale: 1 }
    }, sessionId);
    fs.writeFileSync(path.join(outDir, `${prefix}${String(t).replace('.', '_')}.png`), Buffer.from(shot.data, 'base64'));
  }
  await send('Target.closeTarget', { targetId });
  ws.close();
  console.log('captured', times.length, 'frames to', outDir);
}
main().then(() => process.exit(0)).catch(e => { console.error(e); process.exit(1); });
