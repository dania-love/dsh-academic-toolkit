# Changelog

## [1.2.0] - 2026-12-30

### Added
- **MCP server `mcp/server.py`** (pure Python stdlib, MCP over stdio): 5 tools — `academic_engines_status`, `academic_figure_matlab`, `academic_figure_origin`, `academic_figure_similarity`, `academic_docx`.
- Structured tool metadata: `title`, `annotations`, `outputSchema`, `structuredContent`, and server `instructions` with engine routing (MATLAB/Origin first; matplotlib fallback only when engines are unavailable or the user asks for it).
- Figure tools return a **PNG preview image block** by default (`include_preview`), so the model can inspect the produced figure.
- `mcp/test_mcp.py` protocol-level self-test and `mcp/README.md` (parameters, environment variables, client/DSH bundle snippets, measured timings).

### Fixed
- `scripts/paper_docx.py`: `DEFAULT_PRESETS` now resolves `<package>/specs/format_presets.json` relative to the script instead of an author-local `D:\dsh-local\...` path.

### Verified (author environment, 2026-12-30)
- `mcp/test_mcp.py`: 11 PASS (includes newer-protocol-version fallback to 2025-06-18).
- MATLAB figure (sample_data.csv, line, acad, ieee-tran, 300 dpi): 27.2 s, PDF 10708 B, PNG 38419 B, `.m` 1119 B, meta 1026 B.
- Origin COM figure (sample_data.csv, line, acad): 16.0 s, PDF 19745 B, PNG 56535 B, meta 1072 B.
- Figure similarity: 0.6 s (composite 0.4471 across MATLAB vs Origin renders); `academic_docx`: 0.2 s, 74722 B.

### Changed
- `manifest.json` regenerated for version 1.2.0.

## [1.1.0] - 2026-12-30

### Added (synced from the 2026-12-23/24 toolkit updates)
- **MATLAB / Origin engine entry points**: `MATLAB使用/` (`paper_figure_matlab.py`, `auto_redraw.py`, `figure_similarity.py`, `examples/`, README) and `origin使用/` (`paper_figure_origin.py`, `examples/`, README); compatibility shims `scripts/paper_figure_matlab.py` and `scripts/paper_figure_origin.py`.
- **Knowledge**: `08-Origin-MATLAB-学术绘图通法与原理.md`, `09-熟练度实验记录-Origin-MATLAB.md`, `10-Origin-MATLAB进阶成图-外部检索与实测.md`, `11-MATLAB与Origin学术制图权威规范学习.md` (knowledge now 11 documents).
- **Skill**: `skills/origin-matlab-figure-craft/` (SKILL.md + references/cheatsheet.md); academic skills branch now 25 entries.
- Updated `knowledge/01–07`, `specs/figure_rules.json`, `specs/format_presets.json`, `specs/writing_rules.json`, `templates/`, `scripts/paper_figure.py`, `scripts/paper_docx.py`, and the related skills (academic-figures, paper-format, paper-search, paper-spec-hub, flowchart/block-diagram, office-beautify, etc.).

### Portability
- Removed author-local paths and usernames from shipped files (replaced with placeholders; the author's local `datasets/`, `experiments-summary/` and `_migration_log.md` are **not** distributed).
- MATLAB executable is now resolved from `MATLAB_EXE` / `--matlab` (or PATH `matlab`); Origin's Python from the current interpreter or `WIN32_PY`; `auto_redraw.py` reads `DSH_PY` / `AUTO_REDRAW_PYLIBS` / `PYTHONPATH` instead of hardcoded venv paths; `paper_figure.py` / `paper_docx.py` rely on `PAPER_FIGURE_PYDEPS` or the installed environment.
- Engine policy in docs: when the environment provides MATLAB/Origin interfaces, prefer MATLAB R2025b / Origin 2026; otherwise fall back to `scripts/paper_figure.py` (matplotlib) and state why. The package itself ships no commercial software.

### Changed
- `manifest.json` regenerated for version 1.1.0 (all shipped files + hashes).
- README / AGENT_BOOTSTRAP / SKILL / skills/README updated for the new engines and knowledge; keeps the platform-neutral (any file-reading agent) usage.

## [1.0.0] - 2026-12-15

- Initial open-source import of dsh-academic-toolkit (knowledge 01–07, specs, templates, scripts, 24 skills).
