import io
from pypdf import PdfReader, PdfWriter

def inspect_and_scrub_pdf(file_bytes: bytes):
    reader = PdfReader(io.BytesIO(file_bytes))
    raw_meta = reader.metadata or {}
    leaks = {}

    for key, value in raw_meta.items():
        clean_key = str(key).lstrip("/")
        if value:
            leaks[clean_key] = str(value)

    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    writer.add_metadata({})

    out = io.BytesIO()
    writer.write(out)

    risk = "MEDIUM" if leaks else "SAFE"
    return leaks, risk, out.getvalue()