"""Export the funding atlas as a directed GEXF graph for Gephi."""
import json
from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
NS = "http://www.gexf.net/1.2draft"
ET.register_namespace("", NS)


def tag(name):
    return f"{{{NS}}}{name}"


source = (HERE / "dist/data.js").read_text()
records = json.loads(source.removeprefix("window.FUNDING = ").strip().removesuffix(";"))
root = ET.Element(tag("gexf"), version="1.2")
meta = ET.SubElement(root, tag("meta"))
ET.SubElement(meta, tag("creator")).text = "AI Evaluation Funding Atlas"
ET.SubElement(meta, tag("description")).text = (
    "Directed funder-to-record-to-recipient network. Funding amounts live on record nodes. "
    "Edge weights encode relationships. See export README for scope and counting rules."
)
graph = ET.SubElement(root, tag("graph"), mode="static", defaultedgetype="directed")
fields = {
    "node_type": "string", "roles": "string", "channel": "string",
    "support_type": "string", "record_id": "integer", "status": "string",
    "classification": "string", "currency": "string", "amount": "double",
    "counted": "boolean", "context": "boolean", "fiscal_year": "integer",
    "date": "string", "source": "string", "additional_sources": "string",
    "note": "string", "qualifier": "string", "program": "string",
    "institution": "string", "fy2024": "double", "fy2025": "double",
    "fy2026": "double",
}
attributes = ET.SubElement(graph, tag("attributes"), {"class": "node"})
for name, kind in fields.items():
    ET.SubElement(attributes, tag("attribute"), id=name, title=name, type=kind)
edge_attributes = ET.SubElement(graph, tag("attributes"), {"class": "edge"})
ET.SubElement(edge_attributes, tag("attribute"), id="relationship", title="relationship", type="string")
nodes_xml = ET.SubElement(graph, tag("nodes"))
edges_xml = ET.SubElement(graph, tag("edges"))
entities = {}
nodes = {}
edge_keys = set()


def node(node_id, label, values):
    element = ET.SubElement(nodes_xml, tag("node"), id=node_id, label=label)
    attrs = ET.SubElement(element, tag("attvalues"))
    for name, value in values.items():
        if value is None or value == "":
            continue
        if isinstance(value, bool):
            value = str(value).lower()
        ET.SubElement(attrs, tag("attvalue"), {"for": name, "value": str(value)})
    nodes[node_id] = element


def entity(name, role):
    if name not in entities:
        entities[name] = {"id": f"entity-{len(entities) + 1}", "roles": set()}
    entities[name]["roles"].add(role)
    return entities[name]["id"]


def edge(start, end, relationship):
    key = (start, end, relationship)
    if key in edge_keys:
        return
    edge_keys.add(key)
    element = ET.SubElement(edges_xml, tag("edge"), id=str(len(edge_keys)),
                            source=start, target=end, weight="1", label=relationship)
    attrs = ET.SubElement(element, tag("attvalues"))
    ET.SubElement(attrs, tag("attvalue"), {"for": "relationship", "value": relationship})


for record in records:
    record_id = f"record-{record['id']}"
    values = {name: record.get(name) for name in fields}
    values.update(node_type="Funding record", record_id=record["id"])
    values["additional_sources"] = " | ".join(record.get("additional_sources", []))
    for year, amount in record.get("annual", {}).items():
        values[f"fy{year}"] = amount
    node(record_id, f"{record['recipient']} · {record['title']}", values)
    for funder in record["funders"]:
        edge(entity(funder, "Funder or supporter"), record_id, "supports")
    edge(record_id, entity(record["recipient"], "Recipient"), "recipient")
    institution = record.get("institution")
    if institution and institution != record["recipient"]:
        edge(record_id, entity(institution, "University or institution"), "affiliation")
    if record.get("related_record"):
        edge(record_id, f"record-{record['related_record']}", "co-investor in existing round")

for name, info in entities.items():
    node(info["id"], name, {"node_type": "Entity", "roles": " | ".join(sorted(info["roles"]))})

assert all(start in nodes and end in nodes for start, end, _ in edge_keys)
assert len([key for key in nodes if key.startswith("record-")]) == len(records)
destination = HERE / "gephi"
destination.mkdir(exist_ok=True)
ET.indent(root)
ET.ElementTree(root).write(destination / "funding-ecosystem.gexf", encoding="utf-8", xml_declaration=True)
web_graph = {
    "nodes": [{"id": n.attrib["id"], "label": n.attrib["label"],
               **{a.attrib["for"]: a.attrib["value"] for a in n.findall("./" + tag("attvalues") + "/" + tag("attvalue"))}}
              for n in nodes_xml],
    "edges": [{"source": e.attrib["source"], "target": e.attrib["target"],
               "relationship": e.attrib["label"]} for e in edges_xml],
}
(HERE / "dist/gephi-data.js").write_text(
    "window.GEPHI_GRAPH = " + json.dumps(web_graph, ensure_ascii=True) + ";\n")
print(f"Exported {len(nodes)} nodes, {len(edge_keys)} directed edges, and {len(records)} funding records.")
print(dict(Counter(record["channel"] for record in records)))
