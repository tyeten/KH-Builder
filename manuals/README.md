# Equipment documents

Manuals, spec sheets, quick starts and install guides for the equipment models in the equipment database (`data/equipment/`).

- Layout: `manuals/<model-id>/<type>-<slug>.<ext>`. Types: `manual`, `spec`, `quick`, `install`, `other`. Formats: PDF, Word (.doc/.docx/.rtf/.odt), text, saved web pages (.html/.mht) and images.
- `index.json` is the manifest (`app: "kh-manuals"`, `version: 1`). One entry per document: `model`, `modelName`, `brand`, `part`, `category`, `id`, `type`, `title`, `kind` (`file` = uploaded, `link` = web address), `file` (repo path, or the downloaded copy of a link), `url`, `mime`, `size`, `sha256`, `added`, `fetched`. The parsing module should read this file, not walk the folder.
- The same document records live on each model as `docs` in the model files under `data/equipment/`.

## Adding documents
1. In the app: Hall setup > Equipment Configurator > a model > Documents. Upload a file or add a link.
2. With Admin mode on, open the Equipment database page and Export database. It downloads `kh-equipment-db.zip` (the database files, the uploaded files under `manuals/`, and `manuals/index.json`). Apply it with `python tools/equipment_db.py import kh-equipment-db.zip`.
3. Run `python tools/fetch_manuals.py` to download copies of linked documents and rebuild `index.json`, then `python build.py`.
