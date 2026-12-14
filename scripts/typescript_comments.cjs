// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// Reads [{"name", "text"}, ...] on stdin and prints, for each TypeScript text, its comments (first and last line from 1,
// column, kind, the code before and after it on its lines) and its code compiled without them.
// Run by wrap_comments.py from the folder whose node_modules holds TypeScript.
const { createRequire } = require("node:module");
const ts = createRequire(process.cwd() + "/package.json")("typescript");

function comments({ name, text }) {
  const source = ts.createSourceFile(name, text, ts.ScriptTarget.Latest, true);
  const found = new Map();
  const note = (ranges) => (ranges ?? []).forEach((range) => found.set(range.pos, range));
  (function visit(node) {
    // Text between JSX tags is content: what looks like a comment there is words on the page.
    if (node.kind === ts.SyntaxKind.JsxText) return;
    note(ts.getLeadingCommentRanges(text, node.getFullStart()));
    note(ts.getTrailingCommentRanges(text, node.getEnd()));
    node.getChildren(source).forEach(visit);
  })(source);
  const lines = text.split("\n");
  // Lines end at \n alone, as the caller splits them; TypeScript's own count also ends one at U+2028.
  const starts = [0];
  for (const line of lines) starts.push(starts.at(-1) + line.length + 1);
  const place = (position) => {
    let low = 0;
    for (let high = starts.length - 1; high - low > 1; ) {
      const middle = (low + high) >> 1;
      if (starts[middle] <= position) low = middle;
      else high = middle;
    }
    return { line: low, character: position - starts[low] };
  };
  return [...found.values()].map((range) => {
    const start = place(range.pos);
    const end = place(range.end);
    return {
      first: start.line + 1,
      last: end.line + 1,
      column: start.character,
      block: range.kind === ts.SyntaxKind.MultiLineCommentTrivia,
      before: lines[start.line].slice(0, start.character).trim(),
      after: lines[end.line].slice(end.character).trim(),
    };
  });
}

const code = ({ name, text }) =>
  ts.transpileModule(text, {
    fileName: name,
    compilerOptions: { removeComments: true, jsx: ts.JsxEmit.ReactJSX, target: ts.ScriptTarget.ES2022 },
  }).outputText;

const files = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
process.stdout.write(JSON.stringify(files.map((file) => ({ comments: comments(file), code: code(file) }))));
