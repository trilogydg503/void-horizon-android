// Execute each fixture's real report helper against HTTP success, failure and rejection.
import vm from 'node:vm';
import assert from 'node:assert/strict';
let source = '';
for await (const chunk of process.stdin) source += chunk;
source = source.replace(/^<script>/, '').replace(/<\/script>$/, '');
for (const response of [204, 500, 'reject']) {
  let calls = 0;
  const document = { title: 'pending' };
  const context = vm.createContext({ document, encodeURIComponent, String,
    fetch: async () => { calls++; if (response === 'reject') throw new Error('offline'); return { status: response }; },
  });
  vm.runInContext(source, context);
  vm.runInContext("report('test','answer')", context);
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(calls, 1);
  assert.equal(document.title, response === 204 ? 'done test answer' : 'pending');
}
console.log('PASS: only HTTP 204 publishes completion');
