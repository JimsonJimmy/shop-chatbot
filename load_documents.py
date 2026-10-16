from pathlib import Path
from pypdf import PdfReader
from bs4 import BeautifulSoup

documents = []

for path in sorted(Path("documents").iterdir()):
    if path.suffix == ".pdf":
        reader = PdfReader(path)
        for number, page in enumerate(reader.pages, start=1):
            documents.append({
                "source": path.name,
                "type": "pdf",
                "page": number,
                "text": page.extract_text(),
            })
    elif path.suffix == ".txt":
        documents.append({
            "source": path.name,
            "type": "text",
            "page": 1,
            "text": path.read_text(encoding="utf-8"),
        })
    elif path.suffix == ".html":
        html = path.read_text(encoding="utf-8")
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "nav"]):
            tag.decompose()
        documents.append({
            "source": path.name,
            "type": "website",
            "page": 1,
            "text": soup.get_text(separator="\n", strip=True),
        })
    else:
        print("Skipped:", path.name)

print("Loaded", len(documents), "pieces")
print()
for doc in documents:
    print(doc["source"], "|", doc["type"], "| page", doc["page"], "|", len(doc["text"]), "characters")