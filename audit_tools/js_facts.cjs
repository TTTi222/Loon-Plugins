// Parse stdin as data using the Acorn distributed with Node. Never load a source module.
const fs = require('node:fs');
const acorn = require('internal/deps/acorn/acorn/dist/acorn');
const source = fs.readFileSync(0, 'utf8');
let tree;
let parseMode;
for (const mode of ['script', 'module', 'commonjs-wrapper']) {
  try {
    tree = acorn.parse(source, { ecmaVersion: 'latest', sourceType: mode === 'module' ? 'module' : 'script',
      allowReturnOutsideFunction: mode === 'commonjs-wrapper', locations: true });
    parseMode = mode;
    break;
  } catch {}
}
if (!tree) process.exit(2);
function name(node, depth = 0) {
  if (!node || depth > 5) return '';
  if (node.type === 'Identifier') return node.name;
  if (node.type !== 'MemberExpression') return '';
  const field = node.computed ? node.property.value : node.property.name;
  return typeof field === 'string' ? name(node.object, depth + 1) + '.' + field : '';
}
const calls = {};
const imports = [];
const destinations = new Set();
const keys = /^(?:\$httpClient\.(?:get|post|put|patch|delete|head|options)|\$task\.fetch|fetch|WebSocket|XMLHttpRequest|\$persistentStore\.(?:read|write)|\$prefs\.(?:valueForKey|setValueForKey|removeValueForKey)|\$notification\.post|\$notify|\$config\.[a-zA-Z]+|eval|Function|importScripts)$/;
const stack = [tree];
while (stack.length) {
  const node = stack.pop();
  const callee = name(node.callee);
  if (keys.test(callee)) {
    const occurrence = calls[callee] ||= { count: 0, lines: [] };
    occurrence.count++;
    if (occurrence.lines.length < 8) occurrence.lines.push(node.loc.start.line);
    if (callee.startsWith('$httpClient.') || ['$task.fetch', 'fetch', 'WebSocket'].includes(callee)) {
      let dest = node.arguments[0];
      if (dest?.type === 'ObjectExpression') dest = dest.properties.find(p => (p.key?.name || p.key?.value) === 'url')?.value;
      try {
        destinations.add(new URL(dest.value).hostname);
      } catch {
        destinations.add('(dynamic)');
      }
    }
  }
  if (node.source || ['require', 'importScripts'].includes(callee)) {
    const args = node.source ? [node.source] : node.arguments || [];
    for (const arg of args) {
      imports.push({ kind: callee || 'import', value: typeof arg.value === 'string' ? arg.value : '$dynamic',
        line: node.loc.start.line });
    }
  }
  for (const child of Object.values(node)) {
    if (Array.isArray(child)) {
      for (const item of child) if (item?.type) stack.push(item);
    } else if (child?.type) stack.push(child);
  }
}
console.log(JSON.stringify({ version: acorn.version, parseMode, calls, destinations: [...destinations].sort(), imports }));
