// validação estática de fontes self-hosted — evita copiar o mesmo .woff2 com nomes de peso diferentes.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

/** @param {string} fontsDir diretório com arquivos .woff2 */
export function assertNoDuplicateFontBinaries(fontsDir) {
  const files = fs.readdirSync(fontsDir).filter((f) => f.endsWith('.woff2')).sort();
  const seen = new Map();
  for (const name of files) {
    const buf = fs.readFileSync(path.join(fontsDir, name));
    const hash = crypto.createHash('sha256').update(buf).digest('hex');
    const other = seen.get(hash);
    if (other) {
      throw new Error(`fontes duplicadas (mesmo binário): ${other} e ${name}`);
    }
    seen.set(hash, name);
  }
}

/** @param {string} fontsDir @param {string} cssPath */
export function assertFontCssRefsExist(fontsDir, cssPath) {
  const css = fs.readFileSync(cssPath, 'utf8');
  const urls = [...css.matchAll(/url\(([^)]+\.woff2)\)/gi)].map((m) => m[1].trim());
  for (const ref of urls) {
    const file = path.basename(ref);
    const full = path.join(fontsDir, file);
    if (!fs.existsSync(full)) {
      throw new Error(`css referencia arquivo ausente: ${ref}`);
    }
  }
}