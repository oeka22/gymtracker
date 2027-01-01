// Prüft die gebaute Android-App auf einem laufenden Emulator: Start, Datei-Sicherung, Mitteilung am Pausenende, Neustart.
import { execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
const PKG = 'io.github.oeka22.gymtracker', OUT = 'smoke';
mkdirSync(OUT, { recursive: true });
const adb = (...a) => execFileSync('adb', a, { encoding: 'utf8', maxBuffer: 1e8 });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const shot = n => writeFileSync(`${OUT}/${n}.png`, execFileSync('adb', ['exec-out', 'screencap', '-p'], { maxBuffer: 1e8 }));
let failed = 0;
const ok = (c, n) => { console.log(c ? 'ok   ' : 'FAIL ', n); if (!c) failed++; };
let ws, id = 0;
const waiting = new Map();
async function launch() {
  adb('shell', 'am', 'start', '-W', '-n', `${PKG}/.MainActivity`);
  for (let i = 0; i < 40; i++) {
    await sleep(1000);
    try {
      const pid = adb('shell', 'pidof', PKG).trim();
      adb('forward', 'tcp:9222', `localabstract:webview_devtools_remote_${pid}`);
      const page = (await (await fetch('http://127.0.0.1:9222/json')).json()).find(t => t.type === 'page');
      ws = new WebSocket(page.webSocketDebuggerUrl);
      ws.onmessage = e => { const m = JSON.parse(e.data); waiting.get(m.id)?.(m); waiting.delete(m.id); };
      await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
      if (await js("!!document.querySelector('#main')?.innerHTML")) { await sleep(3000); return; }
    } catch {}
  }
  throw new Error('App startet nicht');
}
async function js(expression) {
  const n = ++id, p = new Promise(r => waiting.set(n, r));
  ws.send(JSON.stringify({ id: n, method: 'Runtime.evaluate', params: { expression, awaitPromise: true, returnByValue: true } }));
  const { result } = await p;
  if (result.exceptionDetails) throw new Error(JSON.stringify(result.exceptionDetails));
  return result.result.value;
}
const act = async (a, q = '') => { await js(`document.querySelector('[data-act="${a}"]${q}').click()`); await sleep(500); };
const stored = () => js("JSON.parse(localStorage.getItem('eisenbuch.v1'))");

try {
  adb('install', '-r', 'android/app/build/outputs/apk/smoke/app-smoke.apk');
  adb('shell', 'pm', 'grant', PKG, 'android.permission.POST_NOTIFICATIONS');
  adb('shell', 'appops', 'set', PKG, 'SCHEDULE_EXACT_ALARM', 'allow');
  await launch();
  shot('1-start');
  ok(await js('!!window.GTNative'), 'Native Brücke aktiv');
  const files = () => adb('shell', 'run-as', PKG, 'ls', 'files');
  ok(files().includes('gymtracker-a.json'), 'Sicherungsdatei angelegt');
  const top = await js("[...document.querySelectorAll('.top h1')].map(e=>e.getBoundingClientRect().top)[0]");
  ok(top > 12, `Kopfzeile unter der Statusleiste (${top})`);
  await js("document.fonts.load('600 16px Barlow')");
  ok(await js("[...document.fonts].some(f=>f.family.includes('Barlow')&&f.status==='loaded')"), 'Schrift aus der App');
  await act('gen');
  await js("location.hash='training'"); await sleep(500);
  await act('start', '[data-id]');
  await act('wdone');
  shot('2-training');
  await act('gdone');
  for (let i = 0; i < 20; i++) {
    const a = (await stored()).active;
    if (!a.rest || a.rest.end - Date.now() < 28000) break;
    await js(`document.querySelector('[data-act="radd"][data-d="-15"]').click()`);
  }
  shot('3-pause');
  ok(/KEEP_SCREEN_ON/.test(adb('shell', 'dumpsys', 'window', 'windows').split('Window #').find(w => w.includes(PKG) && w.includes('mAttrs')) || ''), 'Bildschirm bleibt an');
  const end = (await stored()).active.rest.end;
  adb('shell', 'input', 'keyevent', 'HOME');
  await sleep(Math.max(0, end - Date.now()) + 6000);
  const note = adb('shell', 'dumpsys', 'notification', '--noredact');
  ok(new RegExp(`NotificationRecord[^\\n]*${PKG}`).test(note), 'Mitteilung am Pausenende');
  adb('shell', 'cmd', 'statusbar', 'expand-notifications'); await sleep(1500); shot('4-mitteilung');
  adb('shell', 'cmd', 'statusbar', 'collapse'); await sleep(500);
  adb('shell', 'am', 'force-stop', PKG);
  // Browserspeicher löschen: die App muss sich aus der Datei wiederherstellen
  adb('shell', 'run-as', PKG, 'rm', '-rf', 'app_webview');
  await launch();
  const back = await stored();
  ok(back?.plans?.length > 0 && !!back.active, 'Daten nach Verlust des Browserspeichers wieder da');
  shot('5-wiederhergestellt');
  await js("location.hash='daten'"); await sleep(400); shot('6-daten');
  await act('backup'); await sleep(2500); shot('7-teilen');
  ok(/ChooserActivity|ResolverActivity|intentresolver/i.test(adb('shell', 'dumpsys', 'activity', 'activities')), 'Teilen-Menü für das Backup');
} catch (e) { console.error(e); failed++; try { shot('fehler'); } catch {} }
const log = adb('logcat', '-d');
writeFileSync(`${OUT}/logcat.txt`, log);
const warn = log.split('\n').filter((l, i, all) => /GTNative |Capacitor\/Console.*Uncaught/.test(l) || (/FATAL EXCEPTION/.test(l) && (all[i + 1] || '').includes(PKG)));
console.log(warn.slice(0, 20).join('\n'));
ok(!warn.length, 'keine Fehler im Protokoll');
process.exit(failed ? 1 : 0);
