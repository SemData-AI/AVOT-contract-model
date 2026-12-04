---
name: avot-contract
description: Fill in, change or maintain AVOT contracts (open Finnish IT contract templates in fi/ and en/). Use when the user wants to make a new contract or assignment from the AVOT templates, change a contract made earlier, or edit the templates themselves. Asks the user for every value from fill-model.yaml and writes the finished contract as .md, .docx and .pdf. Triggers - "tee sopimus", "täytä sopimuskortti", "uusi toimeksianto", "make a contract", "fill the contract card", "AVOT".
---

# AVOT contract skill

This repository holds the AVOT contract templates: static terms plus one form (the Contract Card or the Assignment Agreement) that carries every contract-specific value. Your job is to interview the user, fill in the form and assemble the contract package. You are filling in a form, not drafting or giving legal advice.

Talk to the user in the language they write in. The contract language is a separate choice (first question).

## Hard rules

1. **Never change the text of the terms** (`02`, `03`, `04` in `fi/` and `en/`) when making a contract. They are copied into the package unchanged, minus the removable usage notes. A change the parties want is written into the Deviations table of the card, identifying the terms and the clause number.
2. **Never invent a value.** Every value comes from the user or is a default from `fill-model.yaml`. If a required value is missing, ask. If the user does not know yet, write `[TÄYDENNETTÄVÄ]` / `[TO BE COMPLETED]` and list it in the final summary.
3. **A row that keeps its default stays empty** in the "Sovittu arvo" / "Agreed value" column. Only values that differ from the default are written.
4. **Signature blocks.** The signature block is the last thing in the signed document, below everything the parties agree on, under its own subheading "Allekirjoitukset" / "Signatures". Never remove it, never move it, and never put contract content after it. Never fill in the signature itself or the place and date: the parties do that when they sign. Fill in the name row ("Nimenselvennys ja asema" / "Name and position") only with the signatory the user has named for that party (`signatory` in `fill-model.yaml`). If the user has not named one, leave the row empty.
5. **One language per contract.** A Finnish card gets Finnish terms, an English card gets English terms.
6. **The templates are read-only while making or changing a contract.** Never write, overwrite, rename or delete anything in `fi/`, `en/`, `scripts/` or `.claude/`, and never fill in a template file in place. The contract is written as new files in the output folder the user has chosen (see "Output folder").
7. **Never overwrite an existing file without asking.** If a file you are about to write already exists, stop and ask the user. The only exception is Task B, where the user has asked you to change that very contract.
8. If the user asks whether a term is wise, legally valid or suitable for them, you may explain what the clause says and what `06` (the plain-language guide) says about it, and state that AVOT is not legal advice.

## Task A: make a new contract

### 1. Read the model

Read `.claude/skills/avot-contract/fill-model.yaml`. It lists every field, its exact row label in both languages, its default and the question to ask. Follow its stages in order.

### 2. Interview the user

Use the AskUserQuestion tool when it is available; otherwise ask in plain text. Ask in stages, a few questions at a time, never the whole model at once.

- **Stage 0, routing:** language, contract type (`card` or `assignment`), which terms apply, personal data. Ask every routing question; never assume an answer, and in particular never leave the General Delivery Terms out without asking. When asking about them, say that they can be attached to complement the Expert Services Agreement even in pure consulting work, and that every chosen set of terms is copied into the package as an annex. In a card at least one of the General Delivery Terms and the Expert Services Agreement must be chosen. An Assignment Agreement always includes the Expert Services Agreement.
- **Stage 1, parties:** all fields for the customer and the supplier, including who signs for each party. If the user has made contracts before, look for `answers.yaml` files in `contracts/*/` and in any folder the user names, and offer to reuse the user's own company details.
- **Stage 2, subject:** `card_basics` for a card; `assignment` for an Assignment Agreement. For a card with the Expert Services Agreement, ask whether an assignment is agreed now; if so, it goes into section 8 of the card ("Toimeksianto" / "Assignment").
- **Stage 3, values:** for each chosen set of terms, show its `key` rows as a table (reference, item, default) and ask which the user wants to change. Then ask once whether to go through the remaining rows. If not, they keep their defaults. For rows with `options`, accept only those options. If the user changes a row that has a `caution`, tell them what the caution says and ask them to confirm.
- **Stage 4, processing description:** only when personal data is processed. All `required` rows must be filled.
- **Annexes:** ask whether the contract has annexes other than the chosen terms (for example an offer or a description of the work). The chosen terms are always annexes and are not asked about.
- **Stage 5, deviations:** ask whether anything else in the terms is changed. Each deviation needs the terms, the clause number and the agreed wording. Read the clause in question first and check that the deviation actually addresses it. If none, the table gets "Ei poikkeamia" / "No deviations".

### 3. Confirm

Show a compact summary: parties, chosen terms, subject and price, every value that differs from its default, deviations, and anything still marked to be completed. Ask the user to confirm or correct before writing files.

### 4. Write the package

#### Output folder

The user decides where the contract is saved. Ask before writing anything (AskUserQuestion when available), unless the user has already named a place in this conversation. Offer:

- the default, `contracts/` in this repository. It is git-ignored, so the contract does not end up in a public repository;
- a folder of the user's own choice, given as a path (for example a client folder or a synced documents folder).

The idea is that whoever makes contracts keeps them all in one place, one folder per contract, and finds any of them by the parties' names. If the user has saved contracts before (there are folders in `contracts/`, or the user names an earlier place), suggest that same place first.

Inside the chosen place, create a new folder for this contract, named after the parties and the date: `<customer-slug>-<supplier-slug>-<YYYY-MM-DD>/`, for example `tifomo-semdata-2026-12-04/`. A slug is the company name without its company form (Oy, Oyj, Ab, Ltd and the like), in lower case ASCII with hyphens (ä becomes a, ö becomes o). The date is the day the contract is made. Everything that belongs to the contract goes into this folder and nothing else does. Call its full path the output folder. Then check it:

- The output folder must not be `fi/`, `en/`, `scripts/` or `.claude/`, or lie inside any of them. If the user names one of these, explain that they hold the templates and ask for another place.
- If the user chooses a place inside this repository other than `contracts/`, say that it is not git-ignored and that the contract, with the parties' details, could be committed and pushed. Offer to add the folder to `.gitignore`.
- If the output folder already exists and is not empty, do not write into it. Ask whether to use a new name (for example with the suffix `-2`) or whether this is a change to that contract (Task B).
- If the folder cannot be created or written to, say so and ask for another place. Do not fall back to a different folder on your own.

`scripts/avot.py` enforces the same thing: `strip` refuses to write into the template folders or over an existing file, and `docx` and `pdf` refuse to convert the template files. If it refuses, fix the target; do not work around it by writing the file some other way.

Write into the output folder:

| File | Content |
| --- | --- |
| `answers.yaml` | Every answer keyed by the ids in `fill-model.yaml`. This is the source for later changes. |
| `01-…md` | The filled Contract Card, or `05-…md`, the filled Assignment Agreement. Keep the template's file name. |
| the chosen terms | One copy of every set of terms marked "kyllä" / "yes" in the card (`02`, `03`, `04`), made with `python scripts/avot.py strip <template> <target>`. Never hand-copy or retype them. Before reporting, check that the package holds exactly the terms the card says apply: none missing, none extra. |

Filling the card:

1. Create the working copy with `python scripts/avot.py strip <template> <target>`, so the usage notes are gone.
2. Fill table cells by matching the row label from `fill-model.yaml`. Do not reorder, rename or delete rows of the value tables.
3. In "Sovellettavat ehdot" / "Applicable terms", write kyllä/ei or yes/no on every row.
4. Sections that do not apply (for example section 4 when the General Delivery Terms are not chosen, or section 6 without personal data): keep the heading and replace the section body with a single line "–".
5. Assignment: with the Expert Services Agreement and an assignment agreed now, fill section 8 of the card ("Toimeksianto" / "Assignment"). Rows with nothing agreed get "–". Without an assignment, replace the body of section 8 with "–".
6. Annexes: fill the "Liitteet" / "Annexes" table of the signature section (section 9 of the card, section 7 of the Assignment Agreement). List every set of terms marked "kyllä" / "yes", in the order `02`, `03`, `04`, by its full name and version (for example "AVOT Asiantuntijapalvelusopimus, versio 1.0"), then the other annexes the user named. Number them from 1 and delete the unused rows. The list must match the files in the package and the choices in section 2.
7. Signatures: fill the name row as rule 4 says. Check that the signature section is the last section of the card.
8. Remove the separate Assignment Card form: in the card of the package, delete everything from the heading "## Toimeksiantokortti" / "## Assignment Card" to the end of the file. That form is for later assignments and is not part of the signed card.
9. A later assignment under an existing card is written as a separate file `assignment-<n>.md` in the contract's folder: copy the "Toimeksiantokortti" / "Assignment Card" section of the card template (heading, table and signature block), fill it in, and build its `.docx` and `.pdf`. The parties approve it by signing it.
10. Assignment Agreement + personal data: insert the "Henkilötietojen käsittely" / "Processing of personal data" section (section 6 of the Contract Card template, filled) before the signature section, so that the signatures stay last, and list it in the annexes table. Clause 4.6 of the agreement requires it.
11. Assignment Agreement: an A-value that has no row of its own in section 5 goes into the deviations table of section 5 with its reference.

Then build the Word and PDF files from the `.md` files:

```
python scripts/avot.py docx <output folder>/*.md
python scripts/avot.py pdf <output folder>/*.md
```

Quote the path if it contains spaces. You may also pass the output folder itself instead of a pattern; the script then takes every `.md` file in it. Make both formats by default; leave one out only if the user says so.

### Word and PDF output

The skill works the same on Windows, macOS and Linux. The commands in this file are written with `python`. On macOS and Linux the command is usually `python3`: check once with `python --version` and `python3 --version`, and use the one that exists and is Python 3.8 or newer for every command, including the install command below. If neither exists, tell the user that Python 3 is needed (python.org) and stop; do not install Python yourself.

The script needs only Python. Never install or start pandoc, Microsoft Word, LibreOffice or any other program to make these files, and never ask the user to.

- **Word (`.docx`)** is written with the Python standard library. It needs nothing else.
- **PDF** needs one small Python package, ReportLab. Check with `python scripts/avot.py pdf-check`: it prints `reportlab <version>` or `none`.

If it prints `none`, do not install anything silently. Ask the user (AskUserQuestion when available) whether you may install ReportLab, and explain in the question itself, in the user's language:

- what it is: a free, open-source Python library for writing PDF files, long established and published at reportlab.com and on the Python Package Index;
- why it is needed here: only to write the contract as PDF;
- what installing means: a download of a few megabytes (ReportLab and the image library Pillow it depends on), with the exact command you are going to run (see the table below);
- what happens if the user says no: the contract is still complete as `.md` and `.docx`, and the user can make a PDF from the Word file with "Save as PDF".

Offer two options: install ReportLab, or skip the PDF. Install only after the user has said yes in this conversation; an earlier yes from another contract or session does not count.

Which command to use. Try them in this order and show the user the one you run:

| Situation | Command |
| --- | --- |
| Normal case, any system | `python -m pip install --user reportlab` (installs into the user's own Python packages, no administrator rights) |
| pip answers "externally-managed-environment" (Homebrew Python on macOS, recent Linux) or pip is missing | Make a private environment in this repository: `python -m venv .venv`, then `.venv/bin/python -m pip install reportlab` (Windows: `.venv\Scripts\python -m pip install reportlab`). From then on run `scripts/avot.py` with that Python. `.venv/` is git-ignored. |
| Debian or Ubuntu, and the private environment cannot be made either | `sudo apt-get install -y python3-reportlab`. This needs the user's password: give the user the command to run themselves. |

Do not use `--break-system-packages` and do not try other routes. If none of these works, say so and leave the `.md` and `.docx` files. Before checking with `pdf-check` in a later session, look for `.venv` first and use its Python if it is there.

The PDF and the Word file are made from the same `.md` file and look alike: A4, the same tables, page numbers at the foot. They are copies for reading, sending and signing. The `.md` files and `answers.yaml` remain the source: never edit a `.docx` or `.pdf`, and after any change rebuild both so that all three formats say the same thing. The commands replace an earlier `.docx` or `.pdf` of the same name in the output folder; that is expected. If a file cannot be written, it is probably open in another program: ask the user to close it.

If the script warns that no Unicode font was found, tell the user which character it named and ask them to check it in the PDF.

### 5. Report

Tell the user where the package is, list anything marked to be completed, and remind them that the parties sign the card (or the Assignment Agreement) and that the terms are its annexes.

## Task B: change an existing contract

1. Find the contract's folder: look in `contracts/`, or ask the user where the contract was saved. Read `answers.yaml` and the card there. Changed files are written to that same folder, never to the template folders. To regenerate a card with `strip`, pass `--force`, because the card already exists.
2. Ask what changes. Apply rule 1: a change to the terms is a deviation, not an edit.
3. Update `answers.yaml`, regenerate the card from the template (do not patch the old card by hand unless the change is a single cell), rebuild the `.docx` and the `.pdf` (see "Word and PDF output" in Task A).
4. If the contract may already be signed, point out that a signed contract is changed by a written amendment approved by both parties (General Delivery Terms 9.9, Expert Services Agreement 10.1), and offer to write the change as a dated amendment file `amendment-<n>.md` listing the changed rows instead of regenerating the card.

## Task C: maintain the templates

Only when the user explicitly asks to change the AVOT templates themselves.

- Keep `fi/` and `en/` in step: same clause numbers, same references. The English versions carry one extra clause each (language precedence).
- A new or changed default must be changed in four places: the clause text (both languages), the card row (both languages), `fill-model.yaml`, and the guides (`06`, and `fi/07`) if they mention it.
- In the forms (`01`, `05`), the signature section stays last, with the annexes table and the signature table under their own subheadings. New content goes above it.
- Make only the change the user asks for. Do not rename sections, add or remove rows, or rewrite texts that were not part of the request. If something else seems to need changing, say so and ask.
- Never change a version number or a version date. Every template, guide and the fill model stays at version 1.0 (3.12.2026 / 3 December 2026) until the user explicitly asks for a new version.
- Do not copy wording from licensed standard terms into the templates. AVOT is independently drafted and published under CC0.
- Afterwards run `python scripts/avot.py check` and `python scripts/avot.py build-templates`.
