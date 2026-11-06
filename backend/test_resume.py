from app.services.pdf_service import extract_text_from_pdf
from app.agents.resume_agent import analyze_resume

# Change this path to your resume
pdf_path = "resume.pdf"

resume_text = extract_text_from_pdf(pdf_path)

result = analyze_resume(resume_text)

print(result)