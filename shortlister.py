import json
import os
import time
from pathlib import Path

from docx import Document
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel
from pypdf import PdfReader

DEFAULT_MODEL = "llama-3.3-70b-versatile"

DEFAULT_JOB_DESCRIPTION = """
Description
Do you want to solve real customer problems through innovative technology? Do you enjoy working on scalable services in a collaborative team environment? Do you want to see your code directly impact millions of customers worldwide?

At Amazon, we hire the best minds in technology to innovate and build on behalf of our customers. Customer obsession is part of our company DNA, which has made us one of the world's most beloved brands.

Our Software Development Engineers (SDEs) use modern technology to solve complex problems while seeing their work's impact first-hand. The challenges SDEs solve at Amazon are meaningful and influence millions of customers, sellers, and products globally. We seek individuals passionate about creating new products, features, and services while managing ambiguity in an environment where development cycles are measured in weeks, not years.

At Amazon, we believe in ownership at every level. As an SDE-I, you'll own the entire lifecycle of your code - from design through deployment and ongoing operations. This ownership mindset, combined with our commitment to operational excellence, ensures we deliver the highest quality solutions for our customers.

We're looking for curious minds who think big and want to define tomorrow's technology. At Amazon, you'll grow into the high-impact engineer you know you can be, supported by a culture of learning and mentorship. Every day brings exciting new challenges and opportunities for personal growth.
Key job responsibilities
• Collaborate and communicate effectively with experienced cross-disciplinary Amazonians to design, build, and operate innovative products and services that delight our customers, while participating in technical discussions to drive solutions forward.
• Design and develop scalable solutions using cloud-native architectures and microservices in a large distributed computing environment.
• Participate in code reviews and contribute to technical documentation.
• Build and maintain resilient distributed systems that are scalable, fault-tolerant, and cost-effective.
• Leverage and contribute to the development of GenAI and AI-powered tools to enhance development productivity while staying current with emerging technologies.
• Write clean, maintainable code following best practices and design patterns.
• Work in an agile environment practicing CI/CD principles while participating in operational responsibilities including on-call duties.
• Demonstrate operational excellence through monitoring, troubleshooting, and resolving production issues.
Basic Qualifications
- Experience with at least one general-purpose programming language such as Java, Python, C++, C#, Go, Rust, or TypeScript
- Experience with data structure implementation, basic algorithm development, and/or object-oriented design principles
- Currently has, or is in the process of obtaining a bachelor’s degree in Computer Science, Computer Engineering, Data Science, Information Systems, or related STEM fields
- Must be 18 years of age of older
Preferred Qualifications
- Experience from previous technical internship(s) or demonstrated project experience
- Experience with one or more of the following: AI tools for development productivity, Cloud platforms (preferably AWS), Database systems (SQL and NoSQL), Contributing to open-source projects, Version control systems, Debugging and troubleshooting complex systems
- Demonstrated ability to learn and adapt to new technologies quickly
- Basic understanding of software development lifecycle (SDLC)
- Strong problem-solving and analytical skills
- Excellent written and verbal communication skills
"""


class JobDescription(BaseModel):
    role: str
    required_skills: list[str]
    preferred_skills: list[str]
    minimum_experience: float | None
    education_requirements: list[str]
    responsibilities: list[str]


class MatchResult(BaseModel):
    score: float
    details: dict


class Experience(BaseModel):
    company: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skills_used: list[str] = []


class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    total_experience_years: float | None = None
    skills: list[str] = []
    experiences: list[Experience] = []
    education: list[str] = []
    projects: list[str] = []
    certifications: list[str] = []


def get_client() -> Groq:
    """Load environment variables and initialize the Groq API client."""
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found. Set it in your environment or .env file.")
    return Groq(api_key=api_key)


def parse_job_description(
    client: Groq,
    job_description: str,
    model: str = DEFAULT_MODEL,
) -> JobDescription:
    """Extract structured requirements from a raw job description."""
    schema = JobDescription.model_json_schema()
    system_prompt = f"""
You are an expert HR assistant.

Your job is to analyze job descriptions and extract
structured information from them.

Return ONLY valid JSON matching this schema:

{schema}
IMPORTANT:
Do NOT return the schema itself.
Do NOT return fields like "properties", "title" or "type".
Fill the schema with actual information extracted from the job description.

If minimum experience is not mentioned, return null.
If information for a list is missing, return an empty list.
Do not invent information.
"""
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Analyze the following job description:\n\n{job_description}"},
    ]
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format={"type": "json_object"},
    )
    job_data = json.loads(response.choices[0].message.content)
    return JobDescription(**job_data)


def parse_resume(
    client: Groq,
    resume_text: str,
    model: str = DEFAULT_MODEL,
) -> Resume:
    """Extract structured candidate information from resume text."""
    schema = Resume.model_json_schema()
    system_prompt = f"""
You are an expert resume parser.

Extract information from the resume based on its meaning,
not only based on exact section headings.

Different resumes may use different headings.

For example:
- Experience
- Professional Experience
- Work History
- Employment
- Internships

These may all contain relevant experience.

Skills may also appear in the skills section, work experience,
internships or projects.

Return ONLY valid JSON matching this schema:

{schema}

Important rules:

1. Do not invent information.
2. If a value is not available, return null.
3. If a list has no information, return an empty list.
4. Include internships inside experiences.
5. Extract skills mentioned across the entire resume.
"""
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Parse the following resume:\n\n{resume_text}"},
    ]
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format={"type": "json_object"},
    )
    data = json.loads(response.choices[0].message.content)
    return Resume(**data)


def final_score(
    client: Groq,
    job: JobDescription,
    resume: Resume,
    model: str = DEFAULT_MODEL,
) -> MatchResult:
    """Score a parsed resume against a parsed job description."""
    match_schema = MatchResult.model_json_schema()
    prompt = f"""
You are an HR recruiter.

Compare the candidate's resume with the job description.

JOB DESCRIPTION:
{job.model_dump_json(indent=2)}

CANDIDATE RESUME:
{resume.model_dump_json(indent=2)}
Return JSON matching this schema:

{match_schema}

Give me:

1. Candidate name
2. Matching skills
3. Missing important skills
4. Whether experience requirement is met
5. Overall match percentage from 0 to 100
6. A short final verdict

Keep the response concise and easy to read.
"""
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    data = json.loads(response.choices[0].message.content)
    return MatchResult(**data)


def read_pdf(file_path: Path) -> str:
    """Extract text from a PDF file."""
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text


def read_docx(file_path: Path) -> str:
    """Extract text from paragraphs and tables in a DOCX file."""
    document = Document(file_path)
    text = ""
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text += paragraph.text + "\n"

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text += cell.text + "\n"
    return text


def read_resume(file_path: Path) -> str | None:
    """Read text from a supported resume file (.pdf or .docx)."""
    suffix = file_path.suffix.lower()
    if suffix == ".pdf":
        return read_pdf(file_path)
    if suffix == ".docx":
        return read_docx(file_path)
    return None


def main() -> None:
    """Parse resumes in ./resumes, score them against the job description, and print rankings."""
    client = get_client()
    job = parse_job_description(client, DEFAULT_JOB_DESCRIPTION)
    print("Minimum experience:", job.minimum_experience)
    print("Education requirements:", job.education_requirements)

    resume_folder = Path(__file__).resolve().parent / "resumes"
    if not resume_folder.exists():
        print(f"Resume folder not found: {resume_folder}")
        return

    all_results = []
    for file_path in sorted(resume_folder.iterdir()):
        if file_path.suffix.lower() not in {".pdf", ".docx"}:
            continue

        print("\nProcessing:", file_path.name)
        resume_text = read_resume(file_path)
        if not resume_text:
            print("Skipped (empty or unreadable):", file_path.name)
            continue

        parsed_resume = parse_resume(client, resume_text)
        time.sleep(5)
        result = final_score(client, job, parsed_resume)
        time.sleep(5)

        print("Score:", result.score)
        all_results.append({
            "name": parsed_resume.name or file_path.stem,
            "score": result.score,
            "details": result.details,
        })

    if not all_results:
        print("\nNo resumes processed.")
        return

    all_results.sort(key=lambda candidate: candidate["score"], reverse=True)
    top_2 = all_results[:2]
    worst_2 = all_results[-2:]

    print("\nTOP 2 CANDIDATES")
    for candidate in top_2:
        print(candidate["name"], "-", candidate["score"], "%")
        print(candidate["details"])

    print("\nLOWEST 2 CANDIDATES")
    for candidate in worst_2:
        print(candidate["name"], "-", candidate["score"], "%")
        print(candidate["details"])


if __name__ == "__main__":
    main()
