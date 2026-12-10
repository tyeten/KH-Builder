# Equipment database

Every equipment model KH Builder can place in a hall. `python build.py` checks it and embeds it in `index.html`. It replaces the old `data/library.json`.

## Layout

| Path | What it is |
|---|---|
| `db.json` | Database header: `version` (whole number, +1 per published change), `updated`, `source`, `categories` (order and icon), `portTypes` (jack types), `cables`, `changelog` (newest first: `version`, `date`, optional `by`, `changes`). |
| `<category-slug>/<id>.json` | One model per file, e.g. `audio/sm58.json`. The folder is the category name in lower case with dashes (`Security Cameras` → `security-cameras`). |
| `<category-slug>/<id>.<ext>` | The model's card image, if it has one. The model file names it in `img`. |
| `index.json` | Generated list of every model (id, name, category, brand, part #, file, image, jack and document counts, dates). Never edit it by hand. |
| `schema/db.schema.json`, `schema/model.schema.json` | JSON Schema (draft 2020-12) for the two file kinds. Every field is described there. |

Model fields: `id` (stable, never renamed: halls, connections and manuals refer to it), `category`, `brand`, `model` (part #), `name`, `role`, `ports` (jacks: `id`, `label`, `dir` in/out/bi, `type` from `portTypes`, optional `sig`, `phantom`), `qty`, `link`, `portsVerified`, `notes`, `photo`, `instructions`, `docs` (manuals, see `manuals/README.md`), `img`, `imgAR`, `cw`, `pp` (jack positions on the image), `added`, `updated`.

## Tools

```
python tools/equipment_db.py check     # schema + cross checks: unique ids, jack types, categories, folders, image and manual files, index
python tools/equipment_db.py index     # rebuild index.json; moves a model file whose category changed
python tools/equipment_db.py import kh-equipment-db.zip   # apply an export from the app (below), then index + check
python build.py                        # check, index, embed in index.html (refuses to build if check fails)
python tools/fetch_manuals.py          # download linked manuals, fill size/sha256 on model files, rebuild manuals/index.json
```

## Who edits what

- **Users (Admin mode off, the default).** Database models are read-only in the app. "Make an editable copy for this hall" copies a model into the hall (`S.models`); the hall's cards switch to the copy and keep their connections. New models and custom gear made without Admin mode are hall models too. Hall models are saved and exported with the hall setup file, never in this database.
- **Admins (Admin mode on, Equipment Configurator toolbar).** Edits to database models are drafts on that device (browser storage). The Equipment database page lists them and exports `kh-equipment-db.zip` with the next version number and the change notes. Apply it here with `tools/equipment_db.py import`, review the git diff, build and commit. An admin can also move a hall model into the database ("Add to the equipment database").
- Hall setups record the database version they were saved with (`dbv`), and importing a setup made with another version says so.

## Toward a central database

The files are plain JSON with a schema so a server can serve them unchanged later: `db.json` + `index.json` as the catalog, model files fetched by path, and the version number for update checks. Admin mode becomes a signed-in admin role, and the export/import step becomes a save to the server; users keep hall models as they do now.
