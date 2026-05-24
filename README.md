# AI Moderator — Dify Plugin

A modular **Tool** plugin for Dify Workflow / Agent applications that filters
incoming and outgoing messages. Each module is independent and can be wired
into a Workflow node on its own.

## Modules

| Tool                  | Purpose                                                                 | Owner |
| --------------------- | ----------------------------------------------------------------------- | ----- |
| `lang_detect`         | Detect language of input text (`kk` / `ru` / `en` / `mixed`)            | TBD   |
| `pii_ner`             | Detect PII entities (`PERSON`, `ORG`, `LOC`, `PHONE`, `IIN`) and redact | TBD   |
| `toxicity`            | Classify toxicity — returns `score` + `label`                           | TBD   |
| `blacklist_whitelist` | Check text against word lists (exact + fuzzy)                           | TBD   |

> All four modules ship as **stubs** that return hardcoded mock responses.
> The contracts (parameters + outputs) are stable — interns replace the body
> of `_invoke` without touching anything else.

## Project structure

```
aimoderator/
├── manifest.yaml                # Plugin manifest
├── main.py                      # Entrypoint - `python -m main`
├── requirements.txt             # Python deps
├── .env.example                 # Remote-debug config template
├── .gitignore
├── README.md                    # You are here
├── _assets/
│   └── icon.svg                 # Plugin icon (referenced from manifest)
├── provider/
│   ├── ai_moderator.yaml        # Provider definition - lists the 4 tools
│   └── ai_moderator.py          # Provider class (no-op credential validation)
└── tools/
    ├── lang_detect.yaml         # I/O schema
    ├── lang_detect.py           # Tool implementation
    ├── pii_ner.yaml
    ├── pii_ner.py
    ├── toxicity.yaml
    ├── toxicity.py
    ├── blacklist_whitelist.yaml
    └── blacklist_whitelist.py
```

## Local development

Requirements:

- Python **3.12**
- The Dify Plugin CLI (`dify` binary, or `dify-plugin-<os>-<arch>`)

### 1. Install Python dependencies

```powershell
cd aimoderator
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configure remote debugging

Get the remote server URL and debug key from
<https://cloud.dify.ai/plugins>, then:

```powershell
Copy-Item .env.example .env
# edit .env and paste the values
```

`.env` should look like:

```
INSTALL_METHOD=remote
REMOTE_INSTALL_URL=debug.dify.ai:5003
REMOTE_INSTALL_KEY=<your-key>
```

### 3. Run the plugin in dev mode

```powershell
python -m main
```

The plugin registers itself with your Dify workspace and stays online while
the process is running. You can now add any of the four tools to a Workflow
or Agent node and invoke them.

### 4. Package for release

From the parent directory:

```powershell
.\dify plugin package aimoderator
```

This produces `aimoderator.difypkg`, which can be uploaded to a workspace
under **Plugins → Install from local**.

## How to add your module

Each intern owns one of the four tools. The workflow is identical:

1. **Open your tool's `.py` file** under `tools/`. Find the `# TODO:` block —
   that is the only place you need to edit.
2. **Keep the output contract.** The structure returned by
   `self.create_json_message(...)` is consumed by downstream Workflow nodes
   and must match the documented output shape (see below).
   If you need new fields, also update the corresponding `.yaml` schema
   and this README in the same PR.
3. **Add your ML dependency** to `requirements.txt`. Pin it
   (`package==X.Y.Z`) to keep CI reproducible.
4. **Load heavy resources lazily.** Model weights should be loaded the first
   time `_invoke` runs, not at import time — otherwise plugin cold-start
   will time out. Cache them on `self` or as a module-level singleton.
5. **Test locally** with `python -m main` plus a Workflow that calls your
   tool before opening a PR.

### Output contracts (do not break)

```jsonc
// lang_detect
{ "lang": "ru", "confidence": 0.99 }

// pii_ner
{ "has_pii": false, "entities": [], "redacted_text": "<original text>" }

// toxicity
{ "is_toxic": false, "score": 0.01, "label": "non-toxic" }

// blacklist_whitelist
{ "flagged": false, "matched_words": [], "list_type": null }
```

## Notes

- No API credentials are required — `credentials_for_provider` is empty and
  the provider's `_validate_credentials` is a no-op. All inference is local.
- Permissions requested in `manifest.yaml`: `tool` and `storage` (the
  blacklist/whitelist tool may persist lists in plugin storage later).
- Memory budget per invocation is 256 MB in the manifest. Bump it when
  adding real models if needed.
