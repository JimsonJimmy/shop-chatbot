from pypdf import PdfReader

reader = PdfReader("documents/price_list_2023.pdf")
print("pages:", len(reader.pages))

for number , page in enumerate(reader.pages, start=1):
    text = page.extract_text()
    print(f"--- Page {number} ({len(text)} characters) ---")
    print(text)