// Draws one Mermaid diagram as text with Mermaid's own renderer.
// stdin:  {"source": string, "width": number | null, "ascii": boolean}
// stdout: {"text": string} or {"error": string}
import mermaid from 'mermaid';

const read = async (stream) => {
  const chunks = [];
  for await (const chunk of stream) chunks.push(chunk);
  return Buffer.concat(chunks).toString('utf8');
};

const LAYOUT_LINE = /^[ \t]*UpdateLayoutConfig\(.*\)[ \t]*$/gm;
const SIDEWAYS = /^([ \t]*(?:swimlane(?:-beta)?|flowchart|graph))[ \t]+(?:LR|RL)\b/m;

/** Narrower ways to lay out a diagram Mermaid did not fit to the width itself. */
const narrower = (type, source) => {
  if (type === 'c4' || type === 'c4beta') {
    const stacked = source.replace(LAYOUT_LINE, '');
    return [2, 1].map((c4ShapeInRow) => ({ source: stacked, config: { c4: { c4ShapeInRow, c4BoundaryInRow: 1 } } }));
  }
  return SIDEWAYS.test(source) ? [{ source: source.replace(SIDEWAYS, '$1 TB') }] : [];
};

const draw = async ({ source, width, ascii }) => {
  const options = { charset: ascii ? 'ascii' : 'unicode', ...(width ? { maxWidth: width } : {}) };
  const render = (variant) =>
    mermaid.render('termaid', variant.source, { format: 'ascii', ascii: options, config: variant.config });
  const first = await render({ source });
  if (!width || first.columns <= width) return { text: first.text };
  for (const variant of narrower(first.diagramType, source)) {
    const { text, columns } = await render(variant);
    if (columns <= width) return { text };
  }
  return { text: first.text };
};

const answer = await read(process.stdin)
  .then((input) => draw(JSON.parse(input)))
  .catch((error) => ({ error: String(error?.message ?? error) }));
process.stdout.write(JSON.stringify(answer));
