const http = require('http');
const https = require('https');
const fs = require('fs');
const path = require('path');

const AGENT_HOST = 'endpoint-b12cfeb9-375f-4bbf-80d4-a04d017cd95c.agentbase-runtime.aiplatform.vngcloud.vn';
const AGENT_PATH = '/invocations';
const UI_FILE = path.join(__dirname, 'ui', 'index.html');
const PORT = process.env.PORT || 8000;

const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'POST, GET, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, X-GreenNode-AgentBase-User-Id, X-GreenNode-AgentBase-Session-Id',
};

const server = http.createServer((req, res) => {
  if (req.method === 'OPTIONS') {
    res.writeHead(204, CORS);
    res.end();
    return;
  }

  if (req.method === 'GET' && (req.url === '/' || req.url === '/index.html')) {
    fs.readFile(UI_FILE, (err, data) => {
      if (err) {
        res.writeHead(404);
        res.end('ui/index.html not found');
        return;
      }
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
      res.end(data);
    });
    return;
  }

  if (req.method === 'POST' && req.url === '/invocations') {
    const chunks = [];
    req.on('data', c => chunks.push(c));
    req.on('end', () => {
      const body = Buffer.concat(chunks);
      const headers = {
        'Content-Type': 'application/json',
        'Content-Length': body.length,
      };
      const uid = req.headers['x-greennode-agentbase-user-id'];
      const sid = req.headers['x-greennode-agentbase-session-id'];
      if (uid) headers['X-GreenNode-AgentBase-User-Id'] = uid;
      if (sid) headers['X-GreenNode-AgentBase-Session-Id'] = sid;

      const opts = { hostname: AGENT_HOST, path: AGENT_PATH, method: 'POST', headers };
      const proxy = https.request(opts, (upstream) => {
        const parts = [];
        upstream.on('data', c => parts.push(c));
        upstream.on('end', () => {
          res.writeHead(upstream.statusCode, { 'Content-Type': 'application/json', ...CORS });
          res.end(Buffer.concat(parts));
        });
      });
      proxy.on('error', e => {
        res.writeHead(502, CORS);
        res.end(JSON.stringify({ error: e.message }));
      });
      proxy.end(body);
    });
    return;
  }

  res.writeHead(404);
  res.end('Not found');
});

server.listen(PORT, () => {
  console.log(`\n  BanhcanhBeoBum UI  →  http://localhost:${PORT}`);
  console.log('  Ctrl+C to stop\n');
});
