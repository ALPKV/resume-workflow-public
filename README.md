<div align="center">

<img src="assets/workflow-banner.svg" alt="Résumé Workflow timeline: catalog, select, review" width="100%">

# Résumé Workflow

**One evidence library. A focused résumé for each role.**

Python 3.10+ · Standard library only · Runs offline

</div>

Job applications often reuse the same projects and experience. Résumé Workflow keeps those facts in one JSON catalog so you can select the work that fits a role, rather than rewriting the same claims. This public edition includes a curated example catalog based on my work and a small, reusable CLI.

[See the sample résumé in Jake’s template](examples/software-resume.pdf) · [Browse the experience catalog](CATALOG.md) · [Read the data schema](docs/catalog-format.md)

## Try it in a minute

From the repository root, run:

```bash
python workflow.py list
python workflow.py list --tag Python
python workflow.py build --select terpcop flipper rescrub bootcamp code-ninjas --output output/resume.html
```

Open `output/resume.html` in a browser, review the facts, then print to PDF. Choose US Letter and turn off browser headers and footers. Check that the output fits one page before sharing. `--recognition` adds optional awards and certifications.

## How it works

| Step | What you do | What you get |
| --- | --- | --- |
| Record | Keep each project or role as a short, factual entry | A versioned experience library |
| Select | Choose entry IDs that support the role | A draft with only those entries, in your chosen order within each section |
| Review | Read it in your browser and print it to PDF | A ready-to-review résumé, with no automatic upload or submission |

For your own experience, copy `catalog.json` to `catalog.local.json`, edit your copy and insert `--catalog catalog.local.json` before `list` or `build`. Keep any file with personal information out of version control. The CLI does not fetch postings, call an AI service, upload to Overleaf or submit applications. The private workflow's application records, contact details, service configuration and Git history are not part of this repo.

## Test

```bash
python -m unittest -v
```
