---
name: resume-shortlister
description: Screen, parse, and rank candidate resumes (.pdf and .docx) against a job description. Supports pasted/local job descriptions or fetching live listings via Agensi job tools (e.g., Google Jobs or Indeed).
---

# Resume Shortlister

Screen a folder of candidate resumes (`.pdf` and `.docx`) against a target job description, score each candidate from 0 to 100, and return a ranked shortlist with skill gaps and verdicts.

## Inputs

Ask the user for any missing inputs before starting:
- **Resumes location**: Path to the folder containing `.pdf` or `.docx` resumes (defaults to `./resumes`).
- **Job description**: Either a pasted job description, a local file path, or a role/company/location query to look up using an enabled job-listing tool (such as Google Jobs or Indeed).

## Workflow

### 1. Gather the Job Description
- If the user provided a job description text or file, read and use it directly.
- If the user provided a role/company/location instead of a full description and you have a job-search tool enabled (e.g., **Google Jobs** or **Indeed**), call that tool to fetch the job posting details.
- Extract the structured requirements:
  - `role`
  - `required_skills`
  - `preferred_skills`
  - `minimum_experience` (years, or `null` if not stated)
  - `education_requirements`
  - `responsibilities`

### 2. Read & Parse Candidate Resumes
- If running in a local workspace with `shortlister.py` and `GROQ_API_KEY` configured, you can optionally run:
  ```bash
  uv run python shortlister.py
  ```
- Otherwise, process the resumes directly:
  1. List all `.pdf` and `.docx` files in the target resumes folder.
  2. Extract text from each resume (using Python `pypdf` / `python-docx` or available file-reading tools).
  3. Parse each resume into structured fields without inventing any information:
     - `name`, `email`, `phone`
     - `total_experience_years`
     - `skills` (across skills, experience, internships, and projects)
     - `experiences` (including internships: `company`, `role`, `duration`, `description`, `skills_used`)
     - `education`, `projects`, `certifications`

### 3. Score & Rank Candidates
For each parsed resume, evaluate it against the structured job requirements and produce:
- **Candidate name**
- **Overall match percentage (0–100)**
- **Matching skills**
- **Missing important skills**
- **Experience requirement met** (`Yes` / `No` / `Partial` with brief reason)
- **Short final verdict**

Sort all candidates in descending order by match percentage.

## Output Format

Present a concise ranked summary table first, followed by per-candidate breakdowns for the top candidates and lowest-scoring candidates:

```markdown
## Shortlist Summary

| Rank | Candidate | Match % | Experience Met | Verdict |
| --- | --- | --- | --- | --- |
| 1 | ... | ...% | Yes/No | ... |

### Top Candidates
- **Name (Score%)**: Matching skills, missing skills, experience fit, verdict.

### Lowest Candidates
- **Name (Score%)**: Matching skills, missing skills, experience fit, verdict.
```
