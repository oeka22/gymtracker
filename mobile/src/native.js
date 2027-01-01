/* Brücke zwischen der GymTracker-Seite und Android/iOS (Capacitor).
   Wird vor der App geladen und stellt window.GTNative bereit. */
(() => {
  const cap = window.capacitorExports && window.capacitorExports.Capacitor;
  if (!cap || !cap.isNativePlatform()) return;
  const reg = window.capacitorExports.registerPlugin;
  const App = reg('App'), Files = reg('Filesystem'), Share = reg('Share'), Haptics = reg('Haptics'),
    Notify = reg('LocalNotifications'), Awake = reg('KeepAwake'), Clip = reg('Clipboard'), Bars = reg('SystemBars');
  const android = cap.getPlatform() === 'android';
  const log = (w, e) => console.warn('GTNative ' + w, (e && e.message) || e);

  /* Sicherungskopie: Das System darf den Browserspeicher der App bei Platzmangel löschen. Der Stand liegt
     deshalb zusätzlich in zwei abwechselnd geschriebenen Dateien; beim Start gewinnt der neueste lesbare. */
  const SLOTS = ['gymtracker-a.json', 'gymtracker-b.json'], DIR = 'LIBRARY';
  let app = null, slot = 0, ready = false, pending = null, timer = 0, chain = Promise.resolve();
  const readSlot = async path => {
    try {
      const d = JSON.parse((await Files.readFile({ path, directory: DIR, encoding: 'utf8' })).data);
      return d && Array.isArray(d.exercises) && Array.isArray(d.sessions) ? d : null;
    } catch (e) { return null; }
  };
  const flush = () => {
    clearTimeout(timer);
    if (!ready || pending == null) return chain;
    const data = pending;
    pending = null;
    return (chain = chain.then(async () => {
      try {
        await Files.writeFile({ path: SLOTS[slot], directory: DIR, encoding: 'utf8', data });
        slot = 1 - slot;
      } catch (e) { log('Datei', e); app.full(); }
    }));
  };

  /* Mitteilung, wenn die Pause bei gesperrtem Bildschirm endet */
  const NID = 1;
  let mayNotify = false, exact = true, planned = null, away = false, seen = 0;
  async function plan() {
    const n = app.next();
    if (!mayNotify || !n) return;
    planned = n.at;
    const note = { id: NID, title: 'GymTracker', body: n.txt, schedule: { at: new Date(n.at), allowWhileIdle: true } };
    if (android) Object.assign(note, { channelId: 'signal', isExactNotification: exact });
    try { await Notify.schedule({ notifications: [note] }); } catch (e) { planned = null; log('Mitteilung', e); }
  }
  async function unplan() {
    if (planned == null) return;
    if (planned < Date.now()) seen = Date.now();
    planned = null;
    try {
      await Notify.cancel({ notifications: [{ id: NID }] });
      await Notify.removeAllDeliveredNotifications();
    } catch (e) { log('Mitteilung', e); }
  }
  async function checkRights() {
    const before = exact;
    try {
      mayNotify = (await Notify.checkPermissions()).display === 'granted';
      if (android) exact = (await Notify.checkExactNotificationSetting()).exact_alarm === 'granted';
    } catch (e) { log('Rechte', e); }
    if (exact !== before) app.refresh();
  }

  let awake = null;
  window.GTNative = {
    version: '@VERSION@',
    saved(json) { pending = json; clearTimeout(timer); timer = setTimeout(flush, 400); },
    awake(on) {
      if (on === awake) return;
      awake = on;
      (on ? Awake.keepAwake() : Awake.allowSleep()).catch(e => log('Bildschirm', e));
    },
    /* true: das Signal kommt bzw. kam schon als Mitteilung */
    muted: () => (away && planned != null) || Date.now() - seen < 1500,
    vibrate() {
      [[0, 300], [420, 300], [840, 500]].forEach(([wait, duration]) => setTimeout(() => Haptics.vibrate({ duration }).catch(() => {}), wait));
    },
    needExact: () => android && !exact,
    openExact: () => Notify.changeExactNotificationSetting().then(checkRights).catch(e => log('Wecker', e)),
    async askNotify() {
      try { mayNotify = (await Notify.requestPermissions()).display === 'granted'; } catch (e) { log('Rechte', e); }
    },
    copy: string => Clip.write({ string }),
    /* Datei über das Teilen-Menü sichern; false, wenn abgebrochen */
    async share(name, data) {
      const { uri } = await Files.writeFile({ path: name, directory: 'CACHE', encoding: 'utf8', data });
      try { await Share.share({ title: name, files: [uri] }); return true; }
      catch (e) { if (/cancel/i.test((e && e.message) || '')) return false; throw e; }
    },
    async boot(a) {
      app = a;
      Bars.setStyle({ bar: 'StatusBar', style: 'DARK' }).catch(e => log('Statusleiste', e));
      const at = await Promise.all(SLOTS.map(readSlot)).then(([x, y]) => {
        const ax = x ? x.updatedAt || 0 : -1, ay = y ? y.updatedAt || 0 : -1, best = ay > ax ? y : x;
        slot = ay > ax ? 0 : 1;
        if (!x && !y) slot = 0;
        if (best && (best.updatedAt || 0) > a.at) { a.restore(best); pending = null; }
        return Math.max(ax, ay);
      });
      ready = true;
      if (pending == null && a.now() > at) pending = a.json();
      if (pending == null && at < 0) pending = a.json();
      flush();
      App.addListener('pause', () => { away = true; flush(); plan(); });
      App.addListener('resume', () => { away = false; unplan(); checkRights(); });
      if (android) {
        App.addListener('backButton', () => { if (!a.back()) App.minimizeApp(); });
        Notify.createChannel({ id: 'signal', name: 'Training', importance: 5, visibility: 1, vibration: true }).catch(e => log('Kanal', e));
      }
      await checkRights();
      /* Mitteilung einer früheren Sitzung entfernen */
      Notify.cancel({ notifications: [{ id: NID }] }).then(() => Notify.removeAllDeliveredNotifications()).catch(e => log('Mitteilung', e));
    },
  };
})();
