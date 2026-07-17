# API Documentation

Base URL: `http://localhost:8000`

All endpoints except `/api/auth/register` and `/api/auth/login` require an `Authorization: Bearer <token>` header.

Interactive, always-up-to-date docs are also available at `/docs` (Swagger UI) once the backend is running.

---

## Auth

### `POST /api/auth/register`
Register a new user.

**Body:**
```json
{ "name": "Jane Doe", "email": "jane@example.com", "password": "at least 6 chars" }
```

**Response (201):**
```json
{
  "message": "User registered successfully",
  "token": "<jwt>",
  "user": { "id": "...", "name": "Jane Doe", "email": "jane@example.com" }
}
```

### `POST /api/auth/login`
**Body:** `{ "email": "...", "password": "..." }`
**Response (200):** same shape as register.

### `GET /api/auth/me`
Returns the currently authenticated user. Requires auth header.

---

## Resume

### `POST /api/resume/upload`
Multipart form upload. Field name must be `resume`, file must be a PDF, max 5MB.

**Response (201):**
```json
{
  "message": "Resume uploaded successfully",
  "resume": { "id": "...", "originalFileName": "...", "fileSize": 123, "status": "parsed", "createdAt": "..." }
}
```
`status` will be `parsed` if text extraction succeeded, `failed` if it didn't (upload still succeeds either way).

### `GET /api/resume/`
Lists the current user's resumes (excludes full extracted text for a lighter payload).

### `GET /api/resume/{resume_id}`
Full detail for one resume, including extracted text.

### `DELETE /api/resume/{resume_id}`
Deletes the resume record and its file from disk.

---

## Analysis

### `POST /api/analysis/{resume_id}`
Triggers AI analysis of a specific resume. Requires the resume to have extracted text (i.e. `status` is `parsed` or `analyzed`).

**Response (201):**
```json
{
  "message": "Analysis complete",
  "analysis": {
    "extractedSkills": ["..."],
    "experienceSummary": "...",
    "strengths": ["..."],
    "missingSkills": ["..."],
    "suggestedImprovements": ["..."],
    "resumeScore": 78
  }
}
```

### `GET /api/analysis/{resume_id}`
Fetches the most recent analysis for a resume.

---

## Interview

### `POST /api/interview/{resume_id}`
**Body:** `{ "targetRole": "Frontend Developer" }`

Generates 9 questions (3 Easy, 3 Medium, 3 Hard) based on the resume and target role.

**Response (201):**
```json
{
  "message": "Interview questions generated",
  "interviewSet": {
    "targetRole": "Frontend Developer",
    "questions": [
      { "question": "...", "difficulty": "Easy", "category": "Technical", "modelAnswerOrHint": "..." }
    ]
  }
}
```

### `GET /api/interview/{resume_id}`
Fetches the most recent interview set for a resume.

---

## Dashboard

### `GET /api/dashboard/{resume_id}`
Aggregates resume, analysis, and interview data in a single call.

**Response (200):**
```json
{
  "resume": { "id": "...", "originalFileName": "...", "status": "analyzed", "createdAt": "..." },
  "analysis": { "resumeScore": 78, "extractedSkills": ["..."], "missingSkills": ["..."], "...": "..." },
  "interview": { "targetRole": "...", "questions": ["..."] },
  "meta": { "hasAnalysis": true, "hasInterviewSet": true }
}
```
`analysis` and `interview` are `null` if not yet generated — use `meta` to decide what prompts to show.

---

## Error Responses

All errors follow FastAPI's default shape:
```json
{ "detail": "Human-readable message" }
```

Common status codes: `400` (bad input), `401` (missing/invalid/expired token), `404` (not found), `409` (duplicate email), `500` (server error).
