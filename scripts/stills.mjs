// 批量静帧:打包一次,按给定帧号出图(比逐帧开浏览器快得多,83 帧约 29s)。
// 先把本文件复制到 <Remotion工程>/tools/ 下,然后在工程根目录运行:
//   node tools/stills.mjs [--comp MyPromo] [--scale 0.5] [--tag v2] 0 40 100 ...
// 输出到 <工程>/out/stills/<tag>_<帧号>.jpg。依赖 package.json 里的 @remotion/cli(自带 bundler/renderer)。
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { bundle } from '@remotion/bundler';
import { openBrowser, renderStill, selectComposition } from '@remotion/renderer';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
let scale = 0.5;
let tag = 's';
let comp = '';
const frames = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--scale') scale = Number(args[++i]);
  else if (args[i] === '--tag') tag = args[++i];
  else if (args[i] === '--comp') comp = args[++i];
  else frames.push(Number(args[i]));
}
if (!comp) {
  console.error('缺少 --comp <composition id>(见 src/Root.tsx 里的 <Composition id=...>)');
  process.exit(2);
}
const outDir = path.join(root, 'out', 'stills');
fs.mkdirSync(outDir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.join(root, 'src', 'index.ts'), publicDir: path.join(root, 'public') });
const composition = await selectComposition({ serveUrl, id: comp, inputProps: {} });
const browser = await openBrowser('chrome');
const t0 = Date.now();
for (const frame of frames) {
  const output = path.join(outDir, `${tag}_${String(frame).padStart(4, '0')}.jpg`);
  await renderStill({ composition, serveUrl, output, frame, browser, imageFormat: 'jpeg', jpegQuality: 90, scale, inputProps: {} });
}
await browser.close({ silent: true });
console.log(`stills=${frames.length} scale=${scale} secs=${((Date.now() - t0) / 1000).toFixed(1)}`);
