// Carrega células flat do runbook.yaml já parseado — compartilhado por server e testes.

/**
 * @param {{ sections?: Array<{ id?: string; cells?: Array<Record<string, unknown>> }> }} doc
 * @param {{ requireSectionId?: boolean }} [options]
 */
export function cellsFromDoc(doc, { requireSectionId = false } = {}) {
  const seen = new Set();
  const cells = [];
  for (const sec of doc.sections || []) {
    if (requireSectionId && !sec.id) {
      throw new Error(`seção sem id: ${JSON.stringify(sec).slice(0, 80)}`);
    }
    for (const c of sec.cells || []) {
      if (!c.id) throw new Error(`célula sem id na seção ${sec.id}`);
      if (seen.has(c.id)) throw new Error(`id duplicado: ${c.id}`);
      seen.add(c.id);
      const type = c.type || (c.run ? 'shell' : 'markdown');
      cells.push({ ...c, type, section: sec.id });
    }
  }
  return cells;
}
