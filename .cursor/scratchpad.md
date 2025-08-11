# Graph-RAG PoC Plan (Planner)

## Background and Motivation
- Goal: Build a minimal, commercially sensible Graph-RAG PoC that demonstrates quality gains over standard RAG on small English, finance-domain docs, with Chinese outputs and simple code.
- Context: 
  - Runtime: Python 3.11, pip, Jupyter Notebook.
  - Vector store: in-memory; embeddings via `sentence-transformers/all-MiniLM-L6-v2`.
  - Graph store: `NetworkX` (in-memory), with simple visualization via `matplotlib`.
  - NER/RE: Start with ultra-light regex/heuristics; optional `spaCy` module as a non-required enhancement.
  - Generation: Default local `flan-t5-base` (Transformers, CPU) for simplicity; optional OpenAI path if API key is available.
- Success: Clearly show two queries where Graph-RAG improves over standard RAG (cross-document/multi-hop). Print side-by-side outputs and reference contributing graph relations. Keep code minimal and readable in a single Jupyter Notebook.

## Key Challenges and Analysis
- Simplicity vs. Fidelity: Rule-based entity/relation extraction is lightweight but noisy. Mitigate by curating sample docs with clear entity mentions and relation verbs (e.g., acquired, invested, appoints).
- Local Generation Trade-offs: `flan-t5-base` runs locally but is weaker than cloud LLMs. For PoC, acceptable; provide optional OpenAI generator for higher-quality answers without changing pipeline logic.
- Retrieval Fusion: Blend vector similarity with graph traversal. Key is to avoid over-engineering: use a simple union/weighted merge of top-K vector hits and K-hop graph-neighborhood docs.
- Evaluations: Ensure standard RAG and Graph-RAG share the same chunking/embedding to isolate the effect of the graph. Design queries to require multi-hop relationships.
- Visualization: Provide a compact graph view; highlight nodes/edges used in answering to aid explainability.

## High-level Task Breakdown (TDD-oriented)
1) Environment and Notebook Scaffolding
   - Deliverables: `graph_rag_poc.ipynb`, minimal `requirements.txt` (cpu-friendly), instructions in the notebook header.
   - Success criteria: Notebook runs first cell; dependencies install via pip on Windows. Chinese comments and outputs.

2) Sample Finance Documents (3–5, English)
   - Deliverables: In-notebook list of short texts (M&A, investments, leadership changes, products). Each doc has an `id`.
   - Success criteria: Documents render; total size small; coverage supports multi-hop queries.

3) Chunking and Embeddings
   - Deliverables: Simple sentence/paragraph chunking; embeddings via `all-MiniLM-L6-v2`.
   - Success criteria: Embeddings computed on CPU; vector retrieval returns top-K with cosine similarity.

4) Standard RAG Baseline
   - Deliverables: Retrieval function (vector-only), context assembly, generator abstraction with two backends: `flan-t5-base` (default) and optional OpenAI.
   - Success criteria: Q&A works end-to-end; prints retrieved chunk ids and scores for debugging.

5) Rule-based Entity & Relation Extraction
   - Deliverables: Regex/heuristics to extract entities (ORG, PERSON, PRODUCT, INVESTOR) and relations (acquired, invested_in, appointed, partnership). Each relation carries source doc id.
   - Success criteria: Extracted triples populate a `NetworkX` graph; per-doc entity coverage printed; basic precision sanity-check (no empty graphs).

6) Knowledge Graph Construction & Visualization
   - Deliverables: Build graph with typed nodes/edges; visualize with `matplotlib` (labels and basic legend). Option to highlight edges contributing to answers.
   - Success criteria: Graph renders in the notebook; node/edge counts printed; PNG output embedded.

7) Graph-aware Retrieval
   - Deliverables: Query entity extraction; K-hop neighborhood expansion; map neighbor entities to supporting docs; fuse with vector hits (union or weighted merge).
   - Success criteria: Returns fused contexts; prints which graph nodes/edges influenced selection; deterministic small K (e.g., K=1..2).

8) Generation and Side-by-side Comparison
   - Deliverables: Two evaluation queries (cross-doc relationships). For each: run Standard RAG vs Graph-RAG; print answers and the graph elements that helped.
   - Success criteria: At least one query shows a clear accuracy/faithfulness improvement attributable to graph relations.

9) Commercialization Notes
   - Deliverables: A short section listing migration steps: Neo4j persistence, spaCy/Domain NER, FAISS/SQLite-vss vector store, prompt/rewriter improvements.
   - Success criteria: Notes are concise and map 1:1 to current components.

10) Optional spaCy Module (Non-required)
   - Deliverables: Flag `use_spacy`; when true, run spaCy pipeline else fallback to rules. Notebooks cells protected to avoid import crash if not installed.
   - Success criteria: Fallback logic works without spaCy installed.

## Project Status Board (Executor)
- [ ] 1. Create `graph_rag_poc.ipynb` scaffold with dependency checks and headers
- [ ] 2. Add 3–5 finance docs (English) with ids and metadata
- [ ] 3. Implement chunking and `sentence-transformers` embeddings
- [ ] 4. Implement vector-only RAG baseline (retrieval + generator abstraction)
- [ ] 5. Implement rule-based entity/relation extraction
- [ ] 6. Build `NetworkX` graph and visualize
- [ ] 7. Implement graph-aware retrieval (K-hop + fusion)
- [ ] 8. Implement side-by-side evaluation for two queries
- [ ] 9. Add commercialization notes section
- [ ] 10. Add optional spaCy path (feature-flagged)

## Current Status / Progress Tracking (Executor)
- Mode: Executor started.
- Completed: 1) Created `graph_rag_poc.ipynb` scaffold with dependency checks and generator backend switch; added minimal `requirements.txt`.
- Pending: Proceed to task 2 (sample finance docs) after user acknowledges the scaffold works.

## Executor's Feedback or Assistance Requests
- 请在本地运行前两格单元检查依赖与生成后端选择。如 `torch/transformers` 缺失，将自动回退到 OpenAI（若设置 `OPENAI_API_KEY`）。如两者皆不可用，生成会被禁用，但不影响后续搭建。

## Quality and Test Plan
- Queries (proposed):
  1) Which company acquired FinBank in 2023, and who became CEO after the acquisition?
     - Requires merging M&A info (Doc A) with leadership change (Doc B). Multi-hop: Company_A —acquired→ FinBank; Company_A —appointed→ Person_X (CEO).
  2) Which two portfolio companies share the same lead investor, and what sector overlap do they have?
     - Requires investor relations (Doc C/D) and sector tags.
- Output Requirements: For each query, print
  - Standard RAG answer and retrieved chunks (ids/scores)
  - Graph-RAG answer and contributing graph nodes/edges
  - Brief reason why Graph-RAG performed better (in Chinese)

## Dependencies (planned)
- Required: `jupyter`, `networkx`, `matplotlib`, `sentence-transformers`, `transformers`, `torch` (CPU), `scikit-learn` (for cosine if needed or use numpy), `numpy`
- Optional: `openai` (for API-based generation), `spacy` + `en_core_web_sm`
- Notes: Prefer minimal; will guard optional imports with flags and try/except.

## Risk Mitigations
- Rule-based extraction noise: curate triggers (acquired, merger, invested, appointed) and simple title patterns (CEO, CFO). Print extraction summaries for transparency.
- Local model performance: keep contexts small; set conservative max tokens; allow switching to OpenAI for better quality.
- Reproducibility: seed randomness; deterministic top-K; clear logging.

## Lessons
- Include debug prints for retrieval hits and graph edges used in answers.
- Visual feedback accelerates validation; keep the graph small and legible.
- Keep optional modules truly optional with feature flags.



## PDF-to-Markdown Converter Decision (Planner)
### Background and Motivation (PDF Ingestion)
- Need a reliable PDF→Markdown pipeline for mixed-language (Chinese/English) insurance PDFs with tables, lists, headings; outputs ideally in Chinese for downstream RAG.
- Current script `convert_pdfs.py` shells into `markpdfdown/main.py` (LLM vision-based), which failed previously due to missing path; now the tool exists but depends on `OPENAI_API_KEY` and image conversion utilities.

### Key Challenges and Analysis
- markpdfdown (local LLM vision pipeline)
  - Pros: Higher fidelity on scanned PDFs and complex layouts; can translate to Simplified Chinese; table reconstruction possible via prompting.
  - Cons: Requires API key, slower, non-deterministic, paid usage, potential rate limits; larger operational surface.
- Microsoft markitdown (offline extractor)
  - Pros: Fast, deterministic, offline/no API key, simple dependency; good on digital (text) PDFs.
  - Cons: Weak on scanned PDFs without OCR; does not translate; table fidelity varies across documents.

### Decision
- Adopt a hybrid approach with a deterministic-first strategy (preserve original language, no translation):
  1) Default to markitdown for speed and reproducibility on digital PDFs.
  2) Fallback to markpdfdown only when markitdown yields low/empty text or complex layout needs high fidelity (scanned PDFs), and update prompts to keep the source language unchanged.
- Expose flags: `--backend=auto|markitdown|markpdfdown`, `--force-llm`, `--no-llm`, `--translate` (default false; when true, explicitly allow translation if ever needed).

### Success Criteria
- For each sample PDF, produce non-empty Markdown with preserved headings/lists; tables present as Markdown when feasible.
- Language of output MUST match the source document language (no automatic translation by default).
- For scanned PDFs or when `--force-llm`, LLM path reconstructs tables reasonably and also preserves the original language.
- Clear logs indicating backend used and any fallbacks; exit codes reflect success/failure.

### High-level Task Breakdown (PDF Ingestion)
1) Dependencies
   - Add `markitdown` to `requirements.txt` (and keep LLM deps optional as-is).
   - Success: `pip install -r requirements.txt` succeeds on Windows.
2) Converter Abstraction
   - Create a small module `pdf_to_md.py` exposing `convert(pdf_path, backend="auto", force_llm=False, translate=False)` returning Markdown + stats.
   - Implement markitdown path first; detect low-yield (e.g., < N chars) then fallback to markpdfdown when `backend="auto"`.
   - Ensure markpdfdown prompts preserve source language unless `translate=True`.
   - Success: Unit test on provided PDFs returns >0 length Markdown, language preserved, and logs backend choice.
3) CLI Integration
   - Update `convert_pdfs.py` to use the abstraction and expose flags; keep current output paths.
   - Success: Running the script processes both PDFs and writes Markdown with a clear summary.
4) Optional OCR Note (future)
   - If scanned PDFs appear often, consider `ocrmypdf + tesseract` pre-pass before markitdown; not in scope for first iteration.

### Project Status Board (PDF Ingestion)
- [x] A1. Add `markitdown` to `requirements.txt`
- [x] A2. Implement `pdf_to_md.py` with backends and fallback
- [x] A2.1 Update `markpdfdown/main.py` prompts to preserve original language; add optional `--translate`
- [x] A3. Wire `convert_pdfs.py` to new abstraction and add CLI flags
- [x] A4. Smoke-test on `AIA FlexiAchieverSavingsPlan_tc-活享儲蓄計劃.pdf` and `RoyalFortune_Product Brochure_EN.pdf`
- [ ] A5. Document usage and backend selection in README/logs

### New Task Track: Deduplication and Image Preservation
- [ ] B1. Post-process deduplication (minimal code):
      - Remove consecutive duplicate lines
      - Remove high-frequency running headers/footers (regex like `^#?\s*.+\|\s*\d+$`, `^#\s*活享儲蓄計劃$`) keeping first occurrence
      - Collapse duplicate blocks across page boundaries (optional)
- [ ] B2. Prompt tuning in `markpdfdown/main.py` to suppress page headers/footers and repeated titles
- [ ] B3. Image preservation option:
      - Keep page images (do not `rmtree` temp dir), move to `output/assets/<pdf_basename>/`
      - Insert Markdown references per page (e.g., `![Page 1](assets/...)`) or a gallery index
- [ ] B4. CLI flags: `--keep-images`, `--dedup-level simple|aggressive`
- [ ] B5. Tests on current two PDFs to verify reduction in duplicates and working image links

### Executor's Feedback or Assistance Requests (PDF Ingestion)
- 已确认：保持原文语言（中文保持中文，英文保持英文）；不进行默认翻译。仅当显式启用 `--translate` 时才允许翻译。
- 需要澄清：
  1) 去重策略强度：是否允许全局删除“运行标题/页眉页脚”（如 `# 活享儲蓄計劃` 与 `儲蓄及退休收入 | <页码>`）除第一处外？
  2) 是否删除页码信息？建议删除以减少噪声。
  3) 图片保留策略：
     - 选项A：不保留（现状）。
     - 选项B：按页保留（每页插入 `![Page N](...)`）。
     - 选项C：仅生成一个图片索引（文首/文末）。
  4) 输出组织：保留按页分隔还是合并为连续文档？
  5) 触发 LLM 回退的“低产出阈值”（当前约 200 字符）是否调整？

