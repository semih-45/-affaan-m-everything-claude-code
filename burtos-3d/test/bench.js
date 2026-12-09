const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs'); const serveur = require('../outils/serveur.js');
(async () => {
  const { srv, url } = await serveur(path.join(__dirname, '..'));
  const b = await chromium.launch({ args: [] });
  const pg = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
  await pg.goto(url + '/test/webgl.html'); await pg.waitForFunction('window.READY===true');
  await pg.evaluate(() => { const c = document.querySelector('canvas'); const gl = c.getContext('webgl2'); window.sync = () => { const p = new Uint8Array(4); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, p); }; });
  let T = Date.now(); for (let i = 0; i < 4; i++) await pg.evaluate(t => { renderAt(t); sync(); }, i * .1); console.log('rendu+sync :', (Date.now() - T) / 4, 'ms');
  T = Date.now(); for (let i = 0; i < 3; i++) { const d = await pg.evaluate(() => document.querySelector('canvas').toDataURL('image/jpeg', 0.95)); fs.writeFileSync('/tmp/claude-0/-home-user--affaan-m-everything-claude-code/9dad8776-47b8-5646-a087-deb4af3caac2/scratchpad/b.jpg', Buffer.from(d.split(',')[1], 'base64')); } console.log('toDataURL jpeg :', (Date.now() - T) / 3, 'ms');
  T = Date.now(); for (let i = 0; i < 3; i++) await pg.screenshot({ path: '/tmp/claude-0/-home-user--affaan-m-everything-claude-code/9dad8776-47b8-5646-a087-deb4af3caac2/scratchpad/b2.jpg', type: 'jpeg', quality: 95 }); console.log('screenshot jpeg :', (Date.now() - T) / 3, 'ms');
  T = Date.now(); for (let i = 0; i < 3; i++) { await pg.evaluate(t => { renderAt(t); }, i * .1); await pg.screenshot({ path: '/tmp/claude-0/-home-user--affaan-m-everything-claude-code/9dad8776-47b8-5646-a087-deb4af3caac2/scratchpad/b2.jpg', type: 'jpeg', quality: 95 }); } console.log('rendu + screenshot :', (Date.now() - T) / 3, 'ms');
  await b.close(); srv.close();
})();
