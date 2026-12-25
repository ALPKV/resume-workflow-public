# Catalog format

The catalog is one JSON object with `name`, `headline`, `education`, `projects`, `experience`, and optional `recognition`. The first three values are short strings; `recognition` is a list of strings. The projects and experience arrays contain entries such as:

```json
{
  "id": "project-slug",
  "title": "Project name",
  "summary": "What you did and what changed.",
  "tags": ["Python", "Data analysis"],
  "url": "https://example.org/project"
}
```

IDs must be distinct lowercase slugs across both arrays. Add `dates` if useful; omit `url` when the source is private. All links must be HTTPS and must not contain login credentials. Confirm that every role and number is accurate. For shared work, distinguish what you did from what the team built. Only include claims and links you're comfortable publishing in the public catalog.
