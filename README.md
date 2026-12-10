# KH Builder
Builds a bespoke AV instruction manual for each Kingdom Hall. Open `index.html` in a browser. Edit `src/app.html`, then run `python3 build.py`.

The equipment models come from the **KH Equipment Database**, a separate app and repo. KH Builder reads its published `equipment.js` and never changes it. For development, clone it next to this repo (`../KH-Equipment-Database`) and run its `build.py`; KH Builder finds it there first, then at the published address. The address can be changed in the Database source box at the bottom of the Equipment Configurator. See `CLAUDE.md` for project context.
