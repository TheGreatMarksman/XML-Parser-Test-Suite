from xml.dom import minidom
from xml.dom.minidom import parse, parseString, Node
from xml.dom import Node
import csv
from pathlib import Path
from xml.parsers.expat import ExpatError

def count_all_nodes(node):
    """Every node below and including `node` (elements, text, CDATA, comments, PIs)."""
    return 1 + sum(count_all_nodes(c) for c in node.childNodes)

def count_elements(node, tag_name="*"):
    """Elements only; pass a tag name to count just that tag."""
    return node.getElementsByTagName(tag_name).length

def count_by_type(node, node_type):
    """Nodes of one type, e.g. minidom.Node.TEXT_NODE."""
    here = 1 if node.nodeType == node_type else 0
    return here + sum(count_by_type(c, node_type) for c in node.childNodes)

def count_attributes(node):
    return sum(el.attributes.length for el in node.getElementsByTagName("*"))

NODE_NAMES = {v: k.replace("_NODE", "") for k, v in vars(Node).items() if k.endswith("_NODE")}

def dump(node, out, depth=0):
    pad = "  " * depth
    kind = NODE_NAMES[node.nodeType]
    if node.nodeType == node.ELEMENT_NODE:
        attrs = "".join(f" {k}={v!r}" for k, v in node.attributes.items())
        print(f"{pad}{kind} {node.tagName}{attrs}", file=out)
    elif node.nodeType in (node.TEXT_NODE, node.CDATA_SECTION_NODE, node.COMMENT_NODE):
        print(f"{pad}{kind} {node.data!r}", file=out)
    else:
        print(f"{pad}{kind} {node.nodeName}", file=out)
    for child in node.childNodes:
        dump(child, out, depth + 1)


debug = True

test_file_dir = Path("data/test_cases")
output_dir = Path("data/results")

with open("data/results/minidom_table.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["file", "minidom_num_nodes", "minidom_num_attrs", "minidom_notes"])

if debug:
    with open("data/results/minidom_dump.txt", "w", encoding="utf-8") as out:
        for path in sorted(test_file_dir.glob("*.xml")):
            try:
                doc = parse(str(path))
                num_nodes_minidom = count_all_nodes(doc)
                num_attrs_minidom = count_attributes(doc)
                note = "ok"
                print(f"=== {path.name} ===", file=out)
                dump(doc, out, depth=0)
            except ExpatError as e:
                num_nodes_minidom = "N/A"
                note = f"parse error: {e}"


            with open("data/results/minidom_table.csv", "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([path.name, num_nodes_minidom, num_attrs_minidom, note])
else:
    for path in sorted(test_file_dir.glob("*.xml")):
        try:
            doc = parse(str(path))
            num_nodes_minidom = count_all_nodes(doc)
            num_attrs_minidom = count_attributes(doc)
            note = "ok"
        except ExpatError as e:
            num_nodes_minidom = "N/A"
            note = f"parse error: {e}"


        with open("data/results/minidom_table.csv", "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([path.name, num_nodes_minidom, num_attrs_minidom, note])


