// Extrai ids de célula citados no frontmatter dos slides (campo run:).

/** @param {string} text conteúdo do .md */
export function runRefsFromSlideMarkdown(text) {
  if (!text.startsWith('---\n')) return [];
  const end = text.indexOf('\n---', 4);
  if (end === -1) return [];
  const front = text.slice(4, end);
  const refs = [];
  for (const line of front.split('\n')) {
    const trimmed = line.trim();
    if (!trimmed.startsWith('run:')) continue;
    const value = trimmed.slice('run:'.length).trim();
    for (const part of value.replace(/;/g, ',').split(',')) {
      const ref = part.trim();
      if (ref) refs.push(ref);
    }
  }
  return refs;
}