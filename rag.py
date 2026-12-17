import pathlib, chromadb

col = chromadb.PersistentClient("chroma").get_or_create_collection("policies")
for f in pathlib.Path("policies").glob("*.md"):
    for i, chunk in enumerate(f.read_text().split("## ")[1:]):
        col.upsert(ids=[f"{f.name}-{i}"], documents=[chunk], metadatas=[{"source": f.name}])

def search_policies(query: str) -> str:
    """Search HR and IT policy documents."""
    r = col.query(query_texts=[query], n_results=3)
    return "\n\n".join(f"[source: {m['source']}]\n{d}"
                       for d, m in zip(r["documents"][0], r["metadatas"][0]))