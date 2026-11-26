# 🔍 LiteParse OCR — OCRia Nano 1 Studio

**Turn any PDF or image into clean, structured text — locally, on your own CPU.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.6x-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![LiteParse](https://img.shields.io/badge/LiteParse-2.21%2B-1F6FEB?style=for-the-badge&logo=rust&logoColor=white)
![OCRia Nano 1](https://img.shields.io/badge/OCRia--nano--1-8.1M%20params-8A63D2?style=for-the-badge)
![CPU Only](https://img.shields.io/badge/CPU--only-ONNX%20Runtime-005CED?style=for-the-badge&logo=onnx&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-2EA043?style=for-the-badge)

![App screenshot](assets/app-english-invoice-ocr.png)

---

## ✨ What is this?

A tiny **Streamlit** front-end for [LiteParse](https://github.com/run-llama/liteparse) powered by
**[OCRia-nano-1](https://huggingface.co/llamaindex/OCRia-nano-1)** — LlamaIndex's 8.1M-parameter
document parsing model that runs entirely on CPU.

Drop in a scanned PDF, a photo of a receipt, or a screenshot, press **Run OCR**, and get the content
back as **Markdown**, **plain text**, or **JSON** — with tables reconstructed and a one-click download
of the result.

No API keys. No cloud. No GPU.

---

## 🚀 Features

| | |
|---|---|
| 📄 **Multi-format input** | PDF, PNG, JPG/JPEG, WEBP, TIFF |
| 🗂️ **Batch upload** | Select several files at once and process them in one run |
| 🧠 **OCRia-nano-1 backend** | Text-line detector, script router, 4 recognizers (Latin, CJK, RTL, world scripts) + LayoutNet table/layout model |
| 🌍 **Multilingual** | Latin, CJK, right-to-left scripts (e.g. Persian / Arabic) and more — detected per line |
| 📊 **Table & layout recovery** | LayoutNet rebuilds tables and headings from the page structure |
| 🧾 **Three output formats** | Markdown, plain text, JSON |
| 💾 **Download results** | Save each file's output as `.md`, `.txt` or `.json` |
| ⚡ **Fast & cached** | Parser is cached with `st.cache_resource`, so the model loads once per session |
| 🔒 **100% local** | Everything runs in-process through ONNX Runtime |
| 🎚️ **Tunable** | Choose output format and PDF render DPI from the sidebar |
| 🛡️ **Resilient** | `continue_on_page_error=True` — one broken page won't kill the whole document |

---

## 🖼️ Examples

### English invoice → Markdown table

`sample-invoice.pdf` (a vector PDF) comes back as headings plus a reconstructed table:

![English invoice OCR](assets/app-english-invoice-ocr.png)

<details>
<summary><b>📄 Persian / RTL image — OCR from a photo</b></summary>

A Persian page photographed as `image.png` is recognized line by line, right to left:

![Persian image OCR](assets/app-persian-image-ocr.png)

</details>

<details>
<summary><b>📚 Persian / RTL PDF — scanned book page</b></summary>

A scanned Persian book page (`$RMLTEGW.pdf`) parsed into headings and paragraphs:

![Persian PDF OCR](assets/app-persian-pdf-ocr.png)

</details>

---

## 🧩 How it works

```
   PDF / Image
        │
        ▼
 ┌───────────────┐   digital PDFs with a usable text layer skip OCR
 │   LiteParse   │──▶ pages without a text layer
 └───────┬───────┘
         ▼
 ┌───────────────────────────────────────────┐
 │ OCRia-nano-1 (8.1M params, CPU / ONNX)    │
 │  line detector → script router            │
 │  → Latin / CJK / RTL / world recognizers  │
 │  → LayoutNet (tables + layout blocks)     │
 └───────┬───────────────────────────────────┘
         ▼
  Markdown · Text · JSON  →  preview + download
```

---

## ⚙️ Installation

**Requirements:** Python 3.10+ on Windows, macOS or Linux. No GPU required.

```bash
git clone <your-repo-url>
cd ocria-nano

python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

`requirements.txt`:

```txt
streamlit
liteparse
```

---

## ▶️ Run the app

```bash
streamlit run main.py
```

Then open <http://localhost:8501>.

> **First run:** the model weights + ONNX Runtime (~60–75 MB, SHA-256 checked) are downloaded once
> by `models.pull("ocria-nano")` and cached on your machine. After that, startup is instant and fully
> offline.

---

## 🕹️ Usage

1. **Upload** one or more `PDF`, `PNG`, `JPG`, `WEBP` or `TIFF` files in the main panel.
2. *(Optional)* Open the **Settings** sidebar and pick your options:
   - **Output Format** — `markdown` (default), `text`, or `json`
   - **PDF DPI** — `72`–`600` (default `250`, the sweet spot OCRia-nano was tuned for)
3. Press **▶ Run OCR**.
4. Review the extracted content per file, then click **Download `<name>_ocr.<ext>`** to save it.

### Settings reference

| Setting | Values | Default | Notes |
|---|---|---|---|
| Output Format | `markdown`, `text`, `json` | `markdown` | Also sets the download file extension |
| PDF DPI | 72 – 600 | 250 | Higher = better on tiny text, but slower and more memory |

---

## 📁 Project structure

```
.
├── main.py                 # Streamlit app (UI + LiteParse pipeline)
├── requirements.txt        # streamlit, liteparse
├── README.md
└── assets/
    ├── app-english-invoice-ocr.png
    ├── app-persian-image-ocr.png
    ├── app-persian-pdf-ocr.png
    └── sample-invoice.png
```

---

## 🧠 Under the hood

```python
from liteparse import LiteParse, models

models.pull("ocria-nano")          # one-time: weights + ONNX Runtime

parser = LiteParse(
    ocr_enabled=True,
    ocr_backend="ocria-nano",
    output_format="markdown",      # markdown | text | json
    dpi=250,
    continue_on_page_error=True,
)

result = parser.parse("document.pdf")
print(result.text)
```

The same call works for images; LiteParse renders PDF pages at the chosen DPI and only invokes OCR
where the embedded text layer is missing or unreadable.

---

## ⚠️ Known limitations

- Very noisy scans, handwriting and unusual fonts can still produce recognition errors.
- Output format is fixed per run — switch it in the sidebar and re-run to get another flavour.
- The first run requires an internet connection to pull the model package.
- Uploaded files are written to a temporary file and deleted right after parsing.

---

## 📜 License & credits

- **App code:** MIT.
- **LiteParse:** MIT — [run-llama/liteparse](https://github.com/run-llama/liteparse).
- **OCRia-nano-1 weights:** distributed under the **OCRia-nano-1 Model License** (a modified
  OpenRAIL license), separate from the app code — see the
  [model card](https://huggingface.co/llamaindex/OCRia-nano-1).
- Built with [Streamlit](https://streamlit.io) 💜
