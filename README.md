# Can we trust an AI assistant over materials databases?

A trial of a trustworthiness framework for AI in materials science, developed by Dr. Hattrick-Simpers, Dr. Dale and
co-authors (currently under review), applied here to a question-answering assistant over three open materials databases
(Materials Project, JARVIS-DFT and Alexandria), read through their public OPTIMADE interfaces (Materials Project band gaps from its API).

Every check is automatic and compared against the database values, so no AI judge is needed for correctness.
The pilot (folder `pilot/`) uses free models: Gemini 3.5 Flash-Lite (Google AI Studio free tier) and, for
comparison, free models on OpenRouter. See `pilot/README.md` for the steps, results and the scoring fixes made by hand.

Status: pilot (December 2026). Work in progress; numbers are from small samples.

Data: Materials Project (CC BY 4.0), JARVIS-DFT (NIST, public), Alexandria (CC BY 4.0). Please cite the databases
if you use the benchmark files.

Run a step: Actions -> "Materials pilot" -> Run workflow -> steps (for example `discover` or `build_data fetch_more`).
