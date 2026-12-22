// Keeps the builder's pages (builds, art, features) current. A new version is downloaded in the background, every file is checked
// against its SHA-256, and the old version stays until the new one has loaded properly once.
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const SOURCE = process.env.BUILDER_UPDATE_URL || 'https://raw.githubusercontent.com/mechplaysgames/smite2-god-builder/main/update/';
const LIMIT = 40e6, sha = b => crypto.createHash('sha256').update(b).digest('hex');
const newer = (a, b) => { const x = String(a).split('.').map(Number), y = String(b).split('.').map(Number); for (let i = 0; i < 3; i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) > (y[i] || 0); return false; };
const read = f => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return null; } };
const inside = (dir, p) => typeof p === 'string' && /^[\w-][\w./-]*$/.test(p) && !p.includes('..') && path.join(dir, p).startsWith(dir + path.sep);

module.exports = function updater({ bundled, data, fetch, appVersion }) {
  const root = path.join(data, 'updates'), stateFile = path.join(root, 'state.json');
  let state = read(stateFile) || {};
  const save = () => { fs.mkdirSync(root, { recursive: true }); fs.writeFileSync(stateFile + '.tmp', JSON.stringify(state)); fs.renameSync(stateFile + '.tmp', stateFile); };
  const dirOf = v => path.join(root, v), manifest = d => read(path.join(d, 'version.json'));
  const drop = v => { if (v && /^\d+\.\d+\.\d+$/.test(v)) fs.rmSync(dirOf(v), { recursive: true, force: true }); };
  const base = manifest(bundled).version;
  // a version that never finished loading last time is put aside for good
  if (state.trying) { state.bad = [...(state.bad || []), state.trying].slice(-20); if (state.current === state.trying) state.current = state.previous || null; drop(state.trying); state.trying = null; save(); }
  if (state.current && (!newer(state.current, base) || manifest(dirOf(state.current))?.version !== state.current)) { drop(state.current); state.current = null; save(); }
  let site = state.current ? dirOf(state.current) : bundled;

  const get = async (rel, max) => {
    const r = await fetch(SOURCE + rel, { cache: 'no-store', signal: AbortSignal.timeout(60000) });
    if (!r.ok) throw new Error(`${rel}: ${r.status}`);
    const b = Buffer.from(await r.arrayBuffer()); if (b.length > max) throw new Error(`${rel}: too large`); return b;
  };
  return {
    site: () => site, version: () => manifest(site).version,
    // returns {version, notes} when a new version is ready to switch to, {app} when the app file itself must be replaced, else null
    async check() {
      const m = JSON.parse((await get('latest.json', 1e6)).toString('utf8'));
      if (!/^\d+\.\d+\.\d+$/.test(m.version) || !Array.isArray(m.files)) throw new Error('bad update list');
      if (newer(m.minApp || '0', appVersion)) return { app: m.minApp };
      if (!newer(m.version, manifest(site).version) || (state.bad || []).includes(m.version)) return null;
      const out = dirOf(m.version), tmp = out + '.part', have = new Map(manifest(site).files.map(f => [f.sha256, path.join(site, f.path)]));
      if (manifest(out)?.version !== m.version) {
        if (m.files.length > 2000 || m.files.reduce((s, f) => s + f.size, 0) > LIMIT) throw new Error('update too large');
        fs.rmSync(tmp, { recursive: true, force: true });
        for (const f of m.files) {
          if (!inside(tmp, f.path) || !/^[0-9a-f]{64}$/.test(f.sha256)) throw new Error('bad file name');
          let b = null; try { b = have.has(f.sha256) ? fs.readFileSync(have.get(f.sha256)) : null; } catch {}
          if (!b || sha(b) !== f.sha256) b = await get('files/' + f.sha256, LIMIT);
          if (sha(b) !== f.sha256) throw new Error(`${f.path}: checksum does not match`);
          fs.mkdirSync(path.dirname(path.join(tmp, f.path)), { recursive: true }); fs.writeFileSync(path.join(tmp, f.path), b);
        }
        fs.writeFileSync(path.join(tmp, 'version.json'), JSON.stringify(m)); fs.rmSync(out, { recursive: true, force: true }); fs.renameSync(tmp, out);
      }
      state.ready = m.version; save(); return { version: m.version, notes: String(m.notes || '').slice(0, 300) };
    },
    // switch to the downloaded version; it counts as good only once loaded() is called
    use() {
      const v = state.ready; if (!v || !manifest(dirOf(v))) return false;
      state = { ...state, previous: state.current || null, current: v, trying: v, ready: null }; save(); site = dirOf(v); return true;
    },
    pending: () => !!state.ready && newer(state.ready, manifest(site).version),
    loaded() { if (!state.trying) return; drop(state.previous); state.previous = null; state.trying = null; save(); },
    failed() { if (!state.trying) return false; const v = state.trying; state = { ...state, bad: [...(state.bad || []), v].slice(-20), current: state.previous || null, previous: null, trying: null }; save(); site = state.current ? dirOf(state.current) : bundled; drop(v); return true; },
  };
};
