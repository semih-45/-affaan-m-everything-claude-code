// Petit serveur statique local (les modules ES ne se chargent pas en file://)
const http = require('http'), fs = require('fs'), path = require('path');
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.bin': 'application/octet-stream', '.ktx2': 'application/octet-stream', '.exr': 'application/octet-stream', '.hdr': 'application/octet-stream' };
module.exports = function demarrer(racine) {
  return new Promise(ok => {
    const srv = http.createServer((req, res) => {
      const p = path.join(racine, decodeURIComponent(req.url.split('?')[0]));
      if (!p.startsWith(racine)) { res.writeHead(403); return res.end(); }
      fs.readFile(p, (e, d) => { if (e) { res.writeHead(404); return res.end('404'); } res.writeHead(200, { 'Content-Type': TYPES[path.extname(p).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-store' }); res.end(d); });
    });
    srv.listen(0, '127.0.0.1', () => ok({ srv, url: 'http://127.0.0.1:' + srv.address().port }));
  });
};
