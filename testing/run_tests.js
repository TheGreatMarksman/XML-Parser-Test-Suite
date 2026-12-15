// Counts nodes and attributes in every .xml file in test_files with xmldom.
// Output: data/results/xmldom_table.tsv  (file <TAB> nodes <TAB> attributes <TAB> note)
const fs = require("fs");
const path = require("path");
const { DOMParser } = require("@xmldom/xmldom");

const TEST_DIR = "data/test_cases";
const OUT_PATH = "data/results/xmldom_table.tsv";

// Throw on errors so a broken file is reported instead of giving a partial tree.
const parser = new DOMParser({
  errorHandler: {
    warning: () => {},
    error: (msg) => { throw new Error(msg); },
    fatalError: (msg) => { throw new Error(msg); },
  },
});

// Returns [nodes, attributes] for the subtree, counting the node itself.
function count(node) {
  let nodes = 1;
  let attrs = node.nodeType === 1 ? node.attributes.length : 0;
  // xmldom leaves childNodes null on text/comment/CDATA nodes, so walk
  // firstChild/nextSibling, which are null-safe for every node type.
  for (let child = node.firstChild; child; child = child.nextSibling) {
    const [n, a] = count(child);
    nodes += n;
    attrs += a;
  }
  return [nodes, attrs];
}

const NODE_NAMES = {
  1: "ELEMENT", 2: "ATTRIBUTE", 3: "TEXT", 4: "CDATA_SECTION",
  5: "ENTITY_REFERENCE", 6: "ENTITY", 7: "PROCESSING_INSTRUCTION",
  8: "COMMENT", 9: "DOCUMENT", 10: "DOCUMENT_TYPE",
  11: "DOCUMENT_FRAGMENT", 12: "NOTATION",
};

function dump(node, lines, depth = 0) {
  const pad = "  ".repeat(depth);
  const kind = NODE_NAMES[node.nodeType] || `TYPE_${node.nodeType}`;
  let line = `${pad}${kind} name=${JSON.stringify(node.nodeName)}`;

  if (node.nodeType === 1) {
    for (let i = 0; i < node.attributes.length; i++) {
      const a = node.attributes.item(i);
      line += ` ${a.name}=${JSON.stringify(a.value)}`;
    }
  } else if ([3, 4, 8].includes(node.nodeType)) {
    line += ` data=${JSON.stringify(node.data)}`;
  }
  lines.push(line);

  for (let c = node.firstChild; c; c = c.nextSibling) dump(c, lines, depth + 1);
}

const oneLine = (s) => String(s).replace(/\s+/g, " ").trim();

fs.mkdirSync(path.dirname(OUT_PATH), { recursive: true });

const files = fs.readdirSync(TEST_DIR).filter((f) => f.endsWith(".xml")).sort();
const lines = [];
const dumpLines = [];

for (const name of files) {
  try {
    const text = fs.readFileSync(path.join(TEST_DIR, name), "utf8");
    const doc = parser.parseFromString(text, "application/xml");
    const [nodes, attrs] = count(doc); // includes the document node
    lines.push(`${name}\t${nodes}\t${attrs}\tok`);
    dumpLines.push(`=== ${name} ===`);
    dump(doc, dumpLines);
  } catch (e) {
    lines.push(`${name}\tN/A\tN/A\tparse error: ${oneLine(e.message)}`);
  }
}

fs.writeFileSync(OUT_PATH, lines.join("\n") + (lines.length ? "\n" : ""));
console.log(`wrote ${lines.length} rows to ${OUT_PATH}`);

fs.writeFileSync("data/results/xmldom_dump.txt", dumpLines.join("\n") + "\n");