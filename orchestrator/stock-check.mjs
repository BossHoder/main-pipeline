/** Offline unless invoked explicitly by the production discovery step. */
import { launch, binaryInfo } from 'cloakbrowser';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { existsSync, readFileSync } from 'node:fs';
import { parseEnv } from 'node:util';
import { homedir } from 'node:os';
import { join } from 'node:path';

const envFile = new URL('../.env', import.meta.url);
const env = existsSync(envFile) ? parseEnv(readFileSync(envFile, 'utf8')) : {};
const licenseKey = process.env.CLOAK_KEY?.trim() || env.CLOAK_KEY?.trim()
  || process.env.CLOAKBROWSER_LICENSE_KEY?.trim() || env.CLOAKBROWSER_LICENSE_KEY?.trim();

const urls = process.argv.slice(2);
if (urls[0]==='--discover') {
  const {discover}=await import('./stock-search.mjs');
  const jobs=JSON.parse(readFileSync(0,'utf8'));
  if (!Array.isArray(jobs) || !jobs.length || !jobs.every(j=>typeof j.query==='string' && j.query.trim() && Array.isArray(j.providers))) throw Error('Thiếu truy vấn');
  if (!licenseKey || !(await binaryInfo()).installed) throw Error('Cần cấu hình CloakBrowser');
  const browser=await launch({headless:true,licenseKey});
  try {
    console.log(JSON.stringify(await discover(browser,jobs)));
  } finally {await browser.close();}
  process.exitCode=0;
} else {
if (urls.length) {
  const result = spawnSync('python', ['-X','utf8','-c',
    'import sys,json; from orchestrator.handoff import valid_url; [valid_url(s) for s in json.load(sys.stdin)]'],
    {cwd:fileURLToPath(new URL('..',import.meta.url)),input:JSON.stringify(urls),encoding:'utf8'});
  if (result.status !== 0) throw Error('URL chi tiết không hợp lệ hoặc thiếu Python');
}
const info = await binaryInfo();
const key = !!licenseKey || existsSync(join(homedir(), ".cloakbrowser", "license.key"));
console.log(JSON.stringify({installed:info.installed,version:info.version,keyDetected:key}));
}
