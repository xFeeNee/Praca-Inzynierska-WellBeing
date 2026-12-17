const fs = require('node:fs');
const path = require('node:path');

const srcDir = path.resolve(__dirname, 'dist');
const destDir = path.resolve(__dirname, '..', 'backend', 'app', 'static');
const workspace = path.resolve(__dirname, '..');

if (!fs.existsSync(path.join(srcDir, 'index.html'))) {
  throw new Error('Build is missing dist/index.html. Run npm run build first.');
}
if (!destDir.startsWith(workspace + path.sep) || path.basename(destDir) !== 'static') {
  throw new Error('Refusing to replace a directory outside the project static folder.');
}
fs.rmSync(destDir, { recursive: true, force: true });
fs.cpSync(srcDir, destDir, { recursive: true });
console.log('Frontend copied to ' + destDir);
