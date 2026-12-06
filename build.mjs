import { copyFile, mkdir } from 'node:fs/promises';

await mkdir('dist/python', { recursive: true });
await Promise.all([
  copyFile('web.html', 'dist/index.html'),
  copyFile('scheduler.py', 'dist/scheduler.py'),
  ...['pyodide.js', 'pyodide.asm.js', 'pyodide.asm.wasm', 'pyodide-lock.json', 'python_stdlib.zip']
    .map(file => copyFile(`node_modules/pyodide/${file}`, `dist/python/${file}`))
]);
