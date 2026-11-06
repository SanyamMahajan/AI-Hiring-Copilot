from app.services.pdf_service import extract_text_from_pdf

text = extract_text_from_pdf("resume.pdf")

print(text)