import csv
from pathlib import Path

d = Path("data/results")

# file name -> libxml node count and attr count
libxml = {}
xmldom= {}

with open(d / "libxml_table.tsv", encoding="utf-8") as f:
    for name, node_count, attr_count, note in csv.reader(f, delimiter="\t"):
        libxml[name] = (node_count, attr_count, note)
    
with open(d / "xmldom_table.tsv", encoding="utf-8") as f:
    for name, node_count, attr_count, note in csv.reader(f, delimiter="\t"):
        xmldom[name] = (node_count, attr_count, note)

# combine with the minidom rows into a new file
with open(d / "minidom_table.csv", newline="", encoding="utf-8") as f, \
     open(d / "result_table.csv", "w", newline="", encoding="utf-8") as out:
    writer = csv.writer(out)
    writer.writerow(["file", "minidom_num_nodes", "libxml_num_nodes", "xmldom_num_nodes", "minidom_num_attrs", "libxml_num_attrs", "xmldom_num_attrs", "match", "minidom_notes", "libxml_notes", "xmldom_notes"])
    for row in csv.DictReader(f):
        c = libxml.get(row["file"], ("N/A", "N/A", "N/A"))
        x = xmldom.get(row["file"], ("N/A", "N/A", "N/A"))
        if row["minidom_num_nodes"] == c[0] and row["minidom_num_nodes"] == x[0] and row["minidom_num_attrs"] == c[1] and row["minidom_num_attrs"] == x[1]:
            match = "yes"
        else:
            match ="no"
        writer.writerow([row["file"], row["minidom_num_nodes"], c[0], x[0], row["minidom_num_attrs"], c[1], x[1], match, row["minidom_notes"], c[2], x[2]]) 