# Plagiarism Detector

A web-based application that detects and measures textual similarity across multiple uploaded documents (PDF and DOCX), helping educators, researchers, and students identify potential plagiarism through a fast shingling and hashing approach.

---

## Table of Contents

- [Problem Statement & Solution](#problem-statement--solution)
- [System Architecture & Approach](#system-architecture--approach)
- [Database Design](#database-design)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [Execution Modes & Execution Outputs](#execution-modes--execution-outputs)
- [Project Structure](#project-structure)
- [Contact](#contact)

---

## Problem Statement & Solution

### The Problem

Checking multiple documents for plagiarism manually is tedious and error-prone, especially when a teacher has a batch of student submissions or a researcher wants to cross-check drafts. Existing commercial tools are either expensive, require internet access to an external service, or return a black-box score without showing you which documents overlap with which.

### Our Solution & Approach

This project provides a self-hosted Flask web application where you upload a set of PDF or DOCX files and get back a pairwise similarity table immediately — no third-party service, no API key, and no cost. Under the hood, every document is broken into overlapping word sequences (shingles), each shingle is hashed using SHA-256, and the Jaccard similarity coefficient is computed between every pair of documents. A second view renders a sociogram (network graph) so you can see clusters of similar documents at a glance.

We also prototyped a Rabin-Karp polynomial rolling-hash variant during development and compared its results against the SHA-256 approach before settling on the latter for its stronger collision resistance.

---

## System Architecture & Approach

The application is a single-server Python Flask app with no persistent database. All processing happens in memory per request.

```
Browser (User)
     |
     | HTTP POST (multipart form — multiple PDF/DOCX files)
     v
+---------------------------+
|        Flask App          |
|  (app.py)                 |
|                           |
|  1. Save uploaded files   |
|     to /uploads (temp)    |
|                           |
|  2. Extract text          |
|     - PyMuPDF  (PDF)      |
|     - python-docx (DOCX)  |
|                           |
|  3. Shingling             |
|     - sliding window,     |
|       size = 5 words      |
|                           |
|  4. Hashing               |
|     - SHA-256 per shingle |
|     - stored as a set     |
|                           |
|  5. Jaccard Similarity    |
|     - all pairs via       |
|       itertools.combos    |
|                           |
|  6. Store results in      |
|     Flask session         |
|                           |
|  7. Delete temp files     |
+---------------------------+
     |
     | HTTP GET redirect
     v
+---------------------------+
|   index.html (results)    |
|   sociogram.html (graph)  |
+---------------------------+
```

**Why Shingling + Jaccard?**

Shingling converts a document into a set of short overlapping word sequences. Two documents with shared passages will share many identical shingles. Jaccard similarity (intersection / union) then gives a value between 0 and 1 (rendered as a percentage) that directly reflects how much of the two documents overlap.

**Algorithm walk-through:**

1. The document text is split on whitespace into tokens.
2. A sliding window of 5 consecutive tokens forms one shingle (e.g., `"the quick brown fox jumps"`).
3. Each shingle string is hashed with `hashlib.sha256` and stored in a Python `set`.
4. For every pair of documents, the Jaccard coefficient is computed from the intersection and union of their shingle sets.
5. Results are stored in the Flask session and displayed on the results page.

---

## Database Design

This project does not use a relational database or any persistent storage. All data lives in two places:

- **Temporary file storage** — uploaded files are saved to an `uploads/` directory on disk for the duration of text extraction, then deleted immediately after processing.
- **Flask session** — the computed similarity results (a list of dictionaries containing `file1`, `file2`, and `similarity` percentage) are stored in the server-side Flask session and are cleared when the session expires or a new upload is submitted.

### Entity-Relationship Diagram (ERD)

```
[Uploaded File]
    |
    | (extracted text)
    v
[Document]
  - file_path   : str
  - text        : str  (in-memory only)
  - shingle_set : set  (in-memory only)

[Similarity Result]   (stored in session, not on disk)
  - file1       : str  (original filename)
  - file2       : str  (original filename)
  - similarity  : float (0.0 – 100.0, percentage)
```

### Data Dictionary / Schema Highlight

| Field | Type | Description |
|---|---|---|
| `file1` | string | Filename of the first document in a comparison pair |
| `file2` | string | Filename of the second document in a comparison pair |
| `similarity` | float | Jaccard similarity expressed as a percentage (0 – 100) |

---

## Features

- Upload multiple PDF and DOCX files in a single submission.
- Automatic text extraction from both file formats without any pre-processing step.
- Shingling with a configurable window size (default: 5 words) for robust phrase-level comparison.
- SHA-256 hashing of shingles to reduce memory usage and speed up set operations.
- Pairwise Jaccard similarity computed across all uploaded documents simultaneously.
- Results displayed as a sortable table showing every document pair and its similarity percentage.
- Sociogram (network graph) view to visually identify clusters of similar documents.
- Temporary files are deleted from the server after processing — no documents are retained.
- Runs entirely locally; no external API calls or internet access required.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend framework | Python 3, Flask |
| PDF text extraction | PyMuPDF (`fitz`) |
| DOCX text extraction | python-docx |
| Similarity algorithm | Shingling + SHA-256 hashing + Jaccard similarity |
| Frontend templates | Jinja2 HTML templates |
| Session management | Flask server-side session |
| Visualization | Sociogram rendered via JavaScript in `sociogram.html` |

---

## Getting Started

### Prerequisites

- Python 3.8 or higher
- `pip` package manager

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/sahana-selva/plagiarism-detector.git
   cd Plagiarism-Detector
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv

   # On macOS / Linux
   source venv/bin/activate

   # On Windows
   venv\Scripts\activate
   ```

3. Install the required packages:

   ```bash
   pip install -r requirements.txt
   ```

4. Run the application:

   ```bash
   python app.py
   ```

5. Open your browser and go to:

   ```
   http://127.0.0.1:5000
   ```

---

## Execution Modes & Execution Outputs

> Note: This application renders all output live in the browser. There are no pre-generated CSV or image output files — what you see below describes each screen and what it contains.
> To keep a record of your results, take a screenshot of the browser window or copy the table data manually.

---

### Screen 1 — Upload Page (`/`)

When you first open the app, you land on the home page which shows a file upload form.

**What it looks like:**

```
+------------------------------------------------------------+
|              Plagiarism Detector                           |
|------------------------------------------------------------|
|                                                            |
|   Select Documents to Compare:                            |
|   [ Choose Files ]   (PDF and DOCX supported)             |
|                                                            |
|   [ Submit ]                                               |
|                                                            |
+------------------------------------------------------------+
```

- You can select multiple files at once using Ctrl+Click (Windows/Linux) or Cmd+Click (Mac).
- Supported formats: `.pdf` and `.docx`.

**Screenshot placeholder:**

> Place a screenshot of your upload page here.
> Suggested path: `static/screenshots/upload_page.png`
> Markdown to embed it: `![Upload Page](static/screenshots/upload_page.png)`

---

### Screen 2 — Results Table (`/` after POST)

After submitting documents, the app redirects back to the home page and renders a pairwise similarity table below the upload form.

**What it looks like:**

```
+------------------------------------------------------------+
|              Plagiarism Detector                           |
|------------------------------------------------------------|
|  Results                                                   |
|                                                            |
|  Document 1              | Document 2          | Similarity|
|  ------------------------|---------------------|-----------|
|  essay_v1.docx           | essay_v2.docx        |  87.43 % |
|  essay_v1.docx           | reference.pdf        |  12.05 % |
|  essay_v2.docx           | reference.pdf        |  11.89 % |
|                                                            |
|  [ View Sociogram ]                                        |
+------------------------------------------------------------+
```

**How to read the results:**

- Each row compares one document pair.
- A similarity of **70% or above** is a strong indicator of copied or highly overlapping content.
- A similarity of **30–69%** may suggest partial overlap, shared references, or a common template.
- A similarity of **below 30%** generally means the documents are largely distinct.
- All `n*(n-1)/2` pairs are listed, where `n` is the number of uploaded documents.

**Screenshot placeholder:**

> Place a screenshot of your results table here.
> Suggested path: `static/screenshots/results_table.png`
> Markdown to embed it: `![Results Table](static/screenshots/results_table.png)`

---

### Screen 3 — Sociogram View (`/sociogram`)

Clicking **View Sociogram** takes you to a network graph page that visualises relationships between all the uploaded documents.

**What it looks like:**

```
+------------------------------------------------------------+
|              Plagiarism Detector — Sociogram               |
|------------------------------------------------------------|
|                                                            |
|        [essay_v1.docx] ————————— [essay_v2.docx]          |
|               \                                            |
|                \  (thin edge)                              |
|                 \                                          |
|          [reference.pdf]                                   |
|                                                            |
|  Thick edge  = high similarity                             |
|  Thin edge   = low similarity                              |
|  No edge     = documents were not compared / 0% match      |
|                                                            |
+------------------------------------------------------------+
```

**How to read the sociogram:**

- Each **node** represents one uploaded document.
- Each **edge (line)** between two nodes means those two documents have a non-zero similarity score.
- The **weight or thickness** of the edge reflects how similar the two documents are — a thicker or more prominent edge means a higher similarity percentage.
- Documents that form a **tight cluster** (many thick edges between them) are likely sharing a significant amount of content.
- An **isolated node** (no edges or only thin edges) means that document has little to no overlap with the others.

**Screenshot placeholder:**

> Place a screenshot of your sociogram here.
> Suggested path: `static/screenshots/sociogram.png`
> Markdown to embed it: `![Sociogram](static/screenshots/sociogram.png)`

---

### How to Add Your Own Screenshots

Once you run the app and have actual outputs, do the following:

1. Create a `screenshots` folder inside `static/`:
   ```
   static/
   └── screenshots/
       ├── upload_page.png
       ├── results_table.png
       └── sociogram.png
   ```

2. Take screenshots of each page in your browser and save them into that folder.

3. Replace the placeholder lines in this README with the actual image embeds, for example:
   ```markdown
   ![Results Table](static/screenshots/results_table.png)
   ```

---

### Sample / Quick Run

1. Start the server with `python app.py`.
2. Open `http://127.0.0.1:5000`.
3. Upload two or three small DOCX or PDF files.
4. Click Submit and review the results table.
5. Click **View Sociogram** to see the network graph.

### Full Run

1. Collect all the documents you want to check into a single folder.
2. Start the server and open the app in a browser.
3. Select all documents at once (hold Ctrl or Cmd to multi-select).
4. Submit and review the full pairwise results table.
5. Use the Sociogram to spot clusters of similar documents quickly.

**Performance note:** For large batches (20+ documents), processing time increases quadratically since every pair is compared. This is expected behaviour for the current single-threaded implementation.

---

## Project Structure

```
Plagiarism-Detector/
|
|-- app.py                  # Main Flask application — routing, text extraction,
|                           # shingling, hashing, and similarity logic
|
|-- templates/
|   |-- index.html          # Home page (upload form) and results table view
|   |-- sociogram.html      # Network graph visualization of document similarities
|
|-- static/                 # Static assets (CSS, JavaScript for the UI)
|   |-- screenshots/        # Add your output screenshots here (see above)
|
|-- uploads/                # Temporary storage for uploaded files during processing
|                           # (auto-created at runtime; files are deleted after use)
|
|-- venv/                   # Python virtual environment (should NOT be committed to git)
|
|-- requirements.txt        # Python dependencies
|-- .gitignore              # Files and directories excluded from version control
|-- README.md               # This file
```

---

## Contributing

Contributions are welcome. If you find a bug or want to add a feature, here is how to go about it:

1. Fork the repository.
2. Create a new branch for your change:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. Make your changes and commit them with a clear message:
   ```bash
   git commit -m "Add: brief description of what you changed"
   ```
4. Push to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```
5. Open a Pull Request against the `main` branch and describe what you changed and why.

Please keep pull requests focused on a single change. If you are fixing a bug, include a short description of how to reproduce it.

---

## Contact

If you have any questions or feedback, feel free to reach out.

- Sahana — [@sahana-selva](https://github.com/sahana-selva)


