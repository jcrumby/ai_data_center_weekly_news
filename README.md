**AI News Workflow**
- Automates discovery, evaluation, summarisation, and delivery of AI data-centre news using modular collectors, Gemini evaluation, and a templated weekly email.

**Architecture**
- `core/` contains reusable modules: `text` (HTML/date utilities), `rss`, `api`, `listing`, `sources` (collector registry), `workflow` (orchestration helpers), plus shared email, crawler, and Gemini integrations.
- `event/` holds event-specific assets: `config.py` defines site configs and pipeline thresholds, `prompts.py` stores the Gemini templates, `workflow.py` wires event data into the core pipeline, `email_template.html` renders the outbound summary.
- Outputs land in JSON files (`*_raw.json`, `*_scored.json`, `*_summarized.json`) alongside the repository for inspection or reuse.

**Daily Use**
- Activate your virtualenv and ensure dependencies from `requirements.txt` are installed.
- Run `python -m event.workflow` to trigger the full sequence: collect → evaluate → summarise → email. Intermediate JSON snapshots are saved automatically.
- Review console warnings for API/auth issues (e.g. Reuters/CNBC) and adjust site headers or cookies in `event/config.py` as needed.

**Reproducing For A New Event**
1. Copy the `event/` folder to a new package (e.g. `events/my_event/`) and duplicate `event/workflow.py` if you need parallel projects; update the module import path or adjust `PYTHONPATH`.
2. In the new `config.py`, set event-specific constants:
   - Update `OUTPUT_PATHS`, email subject/template strings, thresholds, and any sponsor keyword list.
   - Define each site in `SOURCE_SITES` using the shared structure (`method` of `rss`, `api`, or `listing` plus the relevant keys). Reuse existing API configs as blueprints, respecting the TypedDict hints from `core.types`.
   - For API sources, specify `api_config` with `params_template`, pagination info, field selectors, and optional headers/cookies/preload URLs for auth.
3. Tailor `prompts.py`:
   - Adjust `LISTING_METADATA_PROMPT`, `RELEVANCE_PROMPT`, and `SUMMARY_PROMPT_TEMPLATE` text to reference the new audience.
4. If you require custom email copy, edit or copy the HTML template in the event package.
5. Import the new configuration in your event-specific `workflow.py` and invoke the shared helpers from `core.workflow` exactly as this project does: collect candidates, filter recency, evaluate with Gemini, summarise, and dispatch email.
6. Update `requirements.txt` if additional libraries are needed for the new event; reinstall in your environment.
7. Document the new event module in this README (or a sibling file) and update any automation scripts or schedulers to call `python -m <your_event>.workflow`.

**Maintenance Tips**
- Use the `core/types.py` hints to catch config mistakes in editors or linters.
- Add regression tests under `tests/` for each collector using recorded JSON fixtures so schema changes are surfaced early.
- Periodically refresh API headers (e.g. user agents, anti-bot tokens) and run `playwright install chromium` after dependency updates to keep Crawl4AI functioning.
