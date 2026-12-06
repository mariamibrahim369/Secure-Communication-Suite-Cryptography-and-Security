# Final Report: how to write your section

The report is written as Markdown files in this folder (one per section) and
merged into one Word document at the end. Write in VS Code; submit via pull request.

## Who writes what

| File | Section | Owner |
|---|---|---|
| `00_front_matter.md` | Title page, abstract | TBD |
| `01_introduction.md` | Background, problem, research objectives | TBD |
| `02_literature_survey.md` | Literature survey | Lujy |
| `03_system_architecture.md` | System architecture | Mariam Tarek |
| `04_research_methodology.md` | Research methodology | Mariam Tarek |
| `05_0_implementation_overview.md` | Implementation (intro) | Mariam Tarek |
| `05_1_block_cipher_module.md` | Block cipher module | Mariam Ibrahim |
| `05_2_public_key_module.md` | Public key cryptosystem module | Mariam Tarek |
| `05_3_hashing_integrity_module.md` | Hashing and integrity module | Lujy |
| `05_4_key_management_module.md` | Key management module | Jana |
| `05_5_authentication_module.md` | Authentication module | Habiba |
| `05_6_internet_services_module.md` | Internet services security module | Nada |
| `06_testing_and_results.md` | Testing and results | Mariam Ibrahim (suggested, test lead) |
| `07_discussion_and_conclusion.md` | Analysis of results, conclusion | TBD |
| `08_references.md` | References | Lujy (report editor) |

Rows marked TBD are agreed at the next team meeting.

## Marking criteria (each 25%)

| Criterion | Mainly in |
|---|---|
| Literature survey: critical evaluation and synthesis | 02 |
| Research objectives: clear problem, well-structured objectives | 01 |
| Research methodology: clear, relevant, completely implemented | 04 (+ 03, 05) |
| Analysis of results and conclusions | 06, 07 |

## Writing rules

- **Headings:** each file starts with one `#` heading (a chapter); use `##` and `###` inside.
  Module files `05_1` to `05_6` start with `##` because they sit inside chapter 5.
  Do not number headings by hand: numbers are added automatically.
- **Guidance comments:** the `<!-- ... -->` notes in each file are instructions for you.
  They never appear in the Word document. Delete them when your section is done.
- **Figures:** put images in `figures/` and insert them with
  `![Caption text](figures/my-figure.png)`. Mermaid diagrams do not convert to Word:
  export them as PNG first (mermaid.live → Actions → PNG).
- **Tables:** normal Markdown tables convert to Word tables.
- **Code:** short snippets only (under ~15 lines), in fenced code blocks. Explain, don't paste whole files.
- **Citations:** IEEE style. Cite as `[3]` in the text and add the entry to `08_references.md`.
  Ask Lujy before adding a new reference number, to avoid clashes.
- **Language:** formal, third person ("the system verifies..."), past tense for what was done.
- **Phase questions:** the project's phase questions are listed in the sections that answer them.
  Make sure your section answers yours explicitly: they are asked in the presentation too.

## Building the Word document (at the end)

Requires [pandoc](https://pandoc.org). From the repository root:

```bash
pandoc docs/report/0*.md -o report.docx --toc --number-sections --resource-path=docs/report --reference-doc=docs/report/template.docx
```

`template.docx` (added later) sets fonts, heading styles and margins for the whole report.
Open `report.docx` in Word, check it, then **File → Save As → PDF**.
