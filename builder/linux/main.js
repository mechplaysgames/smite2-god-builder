// Desktop shell for the god builder page. The page itself is kept offline; only update.js goes online, to fetch new versions.
const { app, BrowserWindow, Menu, ipcMain, net, protocol, session, shell } = require('electron');
const fs = require('fs'), path = require('path'), { pathToFileURL } = require('url');
const updater = require('./update');
const PAGE = 'https://github.com/mechplaysgames/smite2-god-builder/releases/latest', STATE = path.join(app.getPath('userData'), 'window.json');
protocol.registerSchemesAsPrivileged([{ scheme: 'builder', privileges: { standard: true, secure: true, supportFetchAPI: true } }]);
if (!app.requestSingleInstanceLock()) app.quit();
app.commandLine.appendSwitch('disable-component-update'); // with spellcheck off below, this stops Chromium's own background downloads
let win, up, offer = null, timer;
const saved = () => { try { return JSON.parse(fs.readFileSync(STATE, 'utf8')); } catch { return {}; } };
const web = url => { if (/^https:\/\//.test(url)) shell.openExternal(url); };

function open() {
  const s = saved();
  win = new BrowserWindow({
    width: s.width || 1240, height: s.height || 860, minWidth: 360, minHeight: 480, title: 'Smite 2 god builder',
    icon: path.join(__dirname, 'icon.png'), backgroundColor: '#131417', autoHideMenuBar: true,
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, sandbox: true, nodeIntegration: false, spellcheck: false },
  });
  win.on('close', () => { try { const [width, height] = win.getNormalBounds ? [win.getNormalBounds().width, win.getNormalBounds().height] : win.getSize(); fs.writeFileSync(STATE, JSON.stringify({ width, height })); } catch {} });
  win.webContents.setWindowOpenHandler(({ url }) => { web(url); return { action: 'deny' }; });
  win.webContents.on('will-navigate', (e, url) => { if (!url.startsWith('builder://app/')) { e.preventDefault(); web(url); } });
  win.webContents.on('did-start-loading', watch);
  win.loadURL('builder://app/index.html');
}
// a new version has 20 seconds to say it loaded, or the app goes back to the one before
function watch() { clearTimeout(timer); timer = setTimeout(() => { if (up.failed()) win.loadURL('builder://app/index.html'); }, 20000); }
const tell = () => { if (offer && win && !win.isDestroyed()) win.webContents.send('update', offer); };
async function look() { try { offer = await up.check() || offer; tell(); } catch (e) { console.error('update check:', e.message); } }

app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
app.on('window-all-closed', () => app.quit());
app.whenReady().then(() => {
  const line = session.fromPartition('updates');
  up = updater({ bundled: path.join(__dirname, 'site'), data: app.getPath('userData'), fetch: (u, o) => line.fetch(u, { ...o, credentials: 'omit' }), appVersion: app.getVersion() });
  if (up.pending()) up.use();
  for (const x of [session.defaultSession, line]) { x.setSpellCheckerLanguages([]); x.setSpellCheckerEnabled(false); } // or Chromium downloads dictionaries from Google
  protocol.handle('builder', req => {
    const SITE = up.site(), file = path.normalize(path.join(SITE, decodeURIComponent(new URL(req.url).pathname)));
    return file.startsWith(SITE + path.sep) && fs.existsSync(file) ? net.fetch(pathToFileURL(file).toString()) : new Response('Not found', { status: 404 });
  });
  session.defaultSession.webRequest.onBeforeRequest({ urls: ['http://*/*', 'https://*/*', 'ws://*/*', 'wss://*/*'] }, (d, done) => done({ cancel: true }));
  session.defaultSession.setPermissionRequestHandler((wc, what, done) => done(what === 'clipboard-sanitized-write'));
  ipcMain.handle('on-top', (e, on) => { win.setAlwaysOnTop(!!on, 'screen-saver'); return win.isAlwaysOnTop(); });
  Menu.setApplicationMenu(Menu.buildFromTemplate([{ label: 'View', submenu: [{ role: 'zoomIn' }, { role: 'zoomOut' }, { role: 'resetZoom' }, { type: 'separator' }, { role: 'togglefullscreen' }, { role: 'quit' }] }]));
  ipcMain.on('loaded', () => { clearTimeout(timer); up.loaded(); tell(); });
  ipcMain.on('use-update', () => { if (!offer) return; if (offer.app) return web(PAGE); if (up.use()) { offer = null; win.webContents.reload(); } });
  ipcMain.handle('version', () => ({ app: app.getVersion(), builds: up.version() }));
  open(); look(); setInterval(look, 4 * 3600e3);
});
