'use strict';
// Compiles Probe.sol -> api/_probe.json {code, at}. Not part of the site build: run by hand when Probe.sol changes.
//   npm i solc@0.8.30 (outside the repository) && node scripts/radar/probe/build.cjs PATH_OF_node_modules
const fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto');
const solc = require(path.resolve(process.argv[2] || 'node_modules', 'solc'));
const src = fs.readFileSync(path.join(__dirname, 'Probe.sol'), 'utf8');
const out = JSON.parse(solc.compile(JSON.stringify({ language: 'Solidity', sources: { 'Probe.sol': { content: src } },
  settings: { optimizer: { enabled: true, runs: 200 }, viaIR: true, evmVersion: 'cancun', metadata: { bytecodeHash: 'none' }, outputSelection: { '*': { '*': ['evm.deployedBytecode.object', 'evm.methodIdentifiers'] } } } })));
const bad = (out.errors || []).filter(e => e.severity === 'error');
if (bad.length) { console.error(bad.map(e => e.formattedMessage).join('\n')); process.exit(1); }
const c = out.contracts['Probe.sol'].Probe.evm, ids = c.methodIdentifiers;
const pick = n => '0x' + ids[Object.keys(ids).find(k => k.startsWith(n + '('))];
fs.writeFileSync(path.join(__dirname, '../../../api/_probe.json'), JSON.stringify({ note: 'scripts/radar/probe/Probe.sol, solc ' + solc.version(),
  source: crypto.createHash('sha256').update(src).digest('hex').slice(0, 16), v4: pick('v4'), v3: pick('v3'), v2: pick('v2'), undo: pick('undo'), reads: pick('reads'), code: '0x' + c.deployedBytecode.object }) + '\n');
console.log('probe', c.deployedBytecode.object.length / 2, 'bytes', ids);
