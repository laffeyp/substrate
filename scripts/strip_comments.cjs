// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// Reads [{"name", "text"}, ...] on stdin and prints each text without its comments, keeping the ones
// at the top of the file and instructions to tools. Fails when the code left is not the code given.
// Run by strip_comments.py from the folder whose node_modules holds TypeScript.
const { createRequire } = require("node:module");
const ts = createRequire(process.cwd() + "/package.json")("typescript");

const DIRECTIVE =
  /^(\/\/|\/\*\*?)\s*(eslint-|eslint |@ts-|@vite|prettier-|c8 |v8 |istanbul |<reference|@jsx|#__PURE__|@__PURE__|global |globals |Stryker |\n \* NOTE:|NOTE:)/;
const LICENCE = /^\/[/*]\s*(SPDX-|Copyright)/;
const LANGUAGES = { ".tsx": ts.ScriptKind.TSX, ".ts": ts.ScriptKind.TS };

const parse = (name, text) =>
  ts.createSourceFile(
    name,
    text,
    ts.ScriptTarget.Latest,
    true,
    LANGUAGES[name.slice(name.lastIndexOf("."))] ?? ts.ScriptKind.JS,
  );

const isEmptyExpression = (node) => ts.isJsxExpression(node) && !node.expression;

function meaning(name, text) {
  const source = parse(name, text);
  const leaves = [];
  (function visit(node) {
    if (isEmptyExpression(node)) return;
    if (ts.isJsxText(node)) {
      if (!node.containsOnlyTriviaWhiteSpaces) leaves.push(node.text.replace(/\s+/g, " ").trim());
      return;
    }
    const children = node
      .getChildren(source)
      .filter(
        (child) =>
          child.kind < ts.SyntaxKind.FirstJSDocNode || child.kind > ts.SyntaxKind.LastJSDocNode,
      );
    if (children.length) children.forEach(visit);
    else if (node.getText(source)) leaves.push(node.getText(source));
  })(source);
  return leaves.join("\u0000");
}

function scriptRanges(name, text) {
  const source = parse(name, text);
  const found = new Map();
  const note = (ranges) =>
    (ranges ?? []).forEach((range) => found.set(range.pos, [range.pos, range.end]));
  const braces = [];
  (function visit(node) {
    if (ts.isJsxText(node)) return;
    if (isEmptyExpression(node)) {
      if (!DIRECTIVE.test(text.slice(node.getStart(source) + 1).trimStart()))
        braces.push([node.getStart(source), node.getEnd()]);
      return;
    }
    note(ts.getLeadingCommentRanges(text, node.getFullStart()));
    note(ts.getTrailingCommentRanges(text, node.getEnd()));
    node.getChildren(source).forEach(visit);
  })(source);
  const first = source.statements[0];
  const start = first ? first.getStart(source) : text.length;
  const attached =
    first && !ts.isImportDeclaration(first) && !/^["']use /.test(first.getText(source));
  return { comments: [...found.values()].sort((a, b) => a[0] - b[0]), braces, start, attached };
}

function styleRanges(text) {
  const comments = [...text.matchAll(/"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|\/\*[\s\S]*?\*\//g)]
    .filter((match) => match[0].startsWith("/*"))
    .map((match) => [match.index, match.index + match[0].length]);
  let start = 0;
  for (const [from, to] of comments) if (!text.slice(start, from).trim()) start = to;
  return { comments, braces: [], start, attached: true };
}

function topRanges(text, { comments, start, attached }) {
  const runs = [];
  for (const range of comments.filter(([, end]) => end <= start)) {
    const last = runs.at(-1)?.at(-1);
    if (last && !/\n\s*\n/.test(text.slice(last[1], range[0]))) runs.at(-1).push(range);
    else runs.push([range]);
  }
  const kept = new Set();
  let described = false;
  for (const [position, run] of runs.entries()) {
    const held = run.filter(([from, to]) => !LICENCE.test(text.slice(from, to)));
    const touches =
      position === runs.length - 1 && attached && !/\n\s*\n/.test(text.slice(run.at(-1)[1], start));
    const keepAll =
      !described &&
      !(
        touches &&
        (position > 0 || held.length < run.length
          ? text.slice(held[0]?.[0] ?? 0).startsWith("/**")
          : true)
      );
    for (const range of run) if (keepAll || LICENCE.test(text.slice(...range))) kept.add(range[0]);
    described ||= keepAll && held.length > 0;
  }
  return kept;
}

function strip({ name, text }) {
  const style = name.endsWith(".css");
  const ranges = style ? styleRanges(text) : scriptRanges(name, text);
  const top = topRanges(text, ranges);
  const gone = [
    ...ranges.comments.filter(
      ([from, to]) => !top.has(from) && !DIRECTIVE.test(text.slice(from, to)),
    ),
    ...ranges.braces,
  ].sort((a, b) => b[0] - a[0]);
  let left = text;
  for (const [from, to] of gone) {
    const lineStart = left.lastIndexOf("\n", from - 1) + 1;
    const lineEnd = (left.indexOf("\n", to) + 1 || left.length + 1) - 1;
    const alone = !left.slice(lineStart, from).trim() && !left.slice(to, lineEnd).trim();
    if (alone) left = left.slice(0, lineStart) + left.slice(Math.min(lineEnd + 1, left.length));
    else if (!left.slice(to, lineEnd).trim())
      left = left.slice(0, from).trimEnd() + left.slice(lineEnd);
    else left = left.slice(0, from) + left.slice(to);
  }
  const same = style
    ? left.replace(/\/\*[\s\S]*?\*\/|\s+/g, "") === text.replace(/\/\*[\s\S]*?\*\/|\s+/g, "")
    : meaning(name, left) === meaning(name, text);
  if (!same) throw new Error(`${name}: removing the comments would change the code`);
  return left;
}

const files = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
process.stdout.write(JSON.stringify(files.map(strip)));
