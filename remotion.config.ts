import { Config } from '@remotion/cli/config';
import fs from 'fs';

// Reuse existing system Chrome/Edge to avoid downloading a duplicate ~300MB browser binary
const candidateBrowsers = [
  process.env.REMOTION_BROWSER_EXECUTABLE,
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
].filter((p): p is string => Boolean(p));

for (const browserPath of candidateBrowsers) {
  if (fs.existsSync(browserPath)) {
    Config.setBrowserExecutable(browserPath);
    break;
  }
}

Config.setVideoImageFormat('jpeg');
Config.setOverwriteOutput(true);
Config.setPixelFormat('yuv420p');
Config.setCodec('h264');
Config.setColorSpace('bt709');
Config.setCrf(18);
Config.setConcurrency(4);
