# Resume Shortlister

An automated resume screening and shortlisting CLI tool built with Python, Pydantic, and Groq (`llama-3.3-70b-versatile`). It extracts structured requirements from a job description, parses `.pdf` and `.docx` resumes into typed schemas, scores each candidate against the role, and prints the top and lowest-scoring candidates.

## Features

- **Job Description Parsing**: Extracts role, required/preferred skills, minimum experience, education requirements, and responsibilities into a `JobDescription` Pydantic model.
- **Resume Extraction**: Reads `.pdf` (`pypdf`) and `.docx` (`python-docx`, including paragraphs and tables) resumes and parses them into a structured `Resume` schema.
- **Candidate Scoring**: Compares each parsed resume against the job description and outputs a percentage match score with detailed feedback (`MatchResult`).
- **Ranking**: Sorts all processed candidates and displays the top 2 and lowest 2 candidates.

## Project Structure

```text
resume-shortlister/
├── shortlister.py      # Main script for parsing, scoring, and ranking resumes
├── resumes/            # Place .pdf and .docx resumes here
├── pyproject.toml      # Project metadata and dependencies
├── requirements.txt    # Pip-compatible dependency list
├── uv.lock             # Locked dependency graph for uv
└── README.md
```

## Setup

### 1. Clone and install dependencies

Using [`uv`](https://docs.astral.sh/uv/) (recommended):

```bash
uv sync
```

Or using `pip`:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure environment variables

Create a `.env` file in the project root with your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

## Usage

1. Place candidate resumes (`.pdf` or `.docx`) inside the `resumes/` directory.
2. Run the shortlister:

```bash
uv run python shortlister.py
```

Or with an activated virtual environment:

```bash
python shortlister.py
```
