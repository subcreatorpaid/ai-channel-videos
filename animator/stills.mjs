// Render many stills of the Long composition with one bundle and one browser.
// node animator/stills.mjs <props.json> <out_dir> <frame,frame,...> [scale]
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition, openBrowser} from '@remotion/renderer';
import fs from 'fs'; import path from 'path';
const [, , propsPath, outDir, frameList, scaleArg] = process.argv;
const inputProps = JSON.parse(fs.readFileSync(propsPath, 'utf8')); const frames = frameList.split(',').map(Number); const scale = Number(scaleArg || 0.25);
fs.mkdirSync(outDir, {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/index.jsx')});
const browserExecutable = process.env.CHROME || undefined;
const browser = await openBrowser('chrome', {browserExecutable, chromiumOptions: {gl: 'angle'}});
const composition = await selectComposition({serveUrl, id: 'Long', inputProps, puppeteerInstance: browser});
for (const f of frames) {
  await renderStill({composition, serveUrl, inputProps, frame: f, output: path.join(outDir, `f${String(f).padStart(6, '0')}.jpg`), imageFormat: 'jpeg', jpegQuality: 80, scale, puppeteerInstance: browser, chromiumOptions: {gl: 'angle'}});
  process.stdout.write('.');
}
await browser.close({silent: true}); console.log('\ndone', frames.length);
