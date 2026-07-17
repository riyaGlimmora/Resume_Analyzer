# Database Schema

MongoDB database, accessed via Beanie (async ODM built on PyMongo's native async client). Each Beanie `Document` class maps to one collection.

## `users`

| Field | Type | Notes |
|---|---|---|
| `_id` | ObjectId | primary key |
| `name` | string | |
| `email` | string | unique, indexed |
| `hashed_password` | string | bcrypt hash, never returned in API responses |
| `created_at` | datetime | |

## `resumes`

| Field | Type | Notes |
|---|---|---|
| `_id` | ObjectId | primary key |
| `user_id` | ObjectId | indexed, references `users._id` |
| `original_file_name` | string | as uploaded by the user |
| `stored_file_name` | string | randomized name on disk, avoids collisions/path traversal |
| `file_path` | string | path on disk |
| `file_size` | int | bytes |
| `mime_type` | string | |
| `extracted_text` | string | raw PDF text, used as input to AI analysis |
| `status` | enum | `uploaded` \| `parsed` \| `analyzed` \| `failed` |
| `created_at`, `updated_at` | datetime | |

## `analyses`

| Field | Type | Notes |
|---|---|---|
| `_id` | ObjectId | primary key |
| `user_id` | ObjectId | indexed |
| `resume_id` | ObjectId | indexed, references `resumes._id` |
| `extracted_skills` | string[] | |
| `experience_summary` | string | |
| `strengths` | string[] | |
| `missing_skills` | string[] | |
| `suggested_improvements` | string[] | |
| `resume_score` | int | 0–100 |
| `created_at` | datetime | |

A resume can have multiple analyses over time (e.g. re-analyzed after edits); the API always returns the most recent one by `created_at`.

## `interview_sets`

| Field | Type | Notes |
|---|---|---|
| `_id` | ObjectId | primary key |
| `user_id` | ObjectId | indexed |
| `resume_id` | ObjectId | indexed, references `resumes._id` |
| `target_role` | string | role the questions are generated for |
| `questions` | subdocument[] | see below |
| `created_at` | datetime | |

**`questions` subdocument:**

| Field | Type | Notes |
|---|---|---|
| `question` | string | |
| `difficulty` | enum | `Easy` \| `Medium` \| `Hard` |
| `category` | string | e.g. Technical, Behavioral, System Design |
| `model_answer_or_hint` | string | |

Questions are embedded as a subdocument array (not a separate collection) since they're always fetched together with their parent set and never queried independently.

## Relationships

```
User (1) ──< (many) Resume ──< (many) Analysis
                            └─< (many) InterviewSet
```

- One user can have many resumes.
- One resume can have many analyses and many interview sets (one per generation/re-generation).
- All child documents store `user_id` in addition to their direct parent reference, so ownership checks never require a join — every query can filter by `user_id` directly.

## Design Decisions

- **Why embedded questions instead of a `questions` collection:** questions have no independent lifecycle — they're created, read, and discarded as a unit with their `InterviewSet`. Embedding avoids an unnecessary join for the single most common read pattern (fetch all questions for a resume).
- **Why `user_id` is duplicated on every child document rather than relying only on `resume_id → resume.user_id`:** it means an authorization check (`resume.user_id == current_user.id`) never requires an extra lookup or a `$lookup` aggregation — a flat `find(resume_id=X, user_id=Y)` is enough to enforce that a user can only see their own data.
