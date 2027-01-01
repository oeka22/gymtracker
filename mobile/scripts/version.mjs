// Überträgt die Version aus package.json in das Xcode-Projekt (Android liest sie in app/build.gradle selbst).
import { readFileSync, writeFileSync } from 'node:fs';
const at = p => new URL('../' + p, import.meta.url);
const { version } = JSON.parse(readFileSync(at('package.json'), 'utf8'));
const [a, b, c] = version.split('.').map(Number), code = a * 10000 + b * 100 + c;
const f = at('ios/App/App.xcodeproj/project.pbxproj');
writeFileSync(f, readFileSync(f, 'utf8').replace(/MARKETING_VERSION = [^;]+;/g, `MARKETING_VERSION = ${version};`).replace(/CURRENT_PROJECT_VERSION = [^;]+;/g, `CURRENT_PROJECT_VERSION = ${code};`));
console.log(`Version ${version} (${code})`);
