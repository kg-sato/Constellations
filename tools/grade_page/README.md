# The owner's grading page

One pet at a time as a turnable 3D model in the game's light, a grade from 1 to 10 and a note. A private artifact; the grades lie in its database, collection `grades`, one document for each pet (`grade`, `note`, `made` = which model he saw, `at`).

- `python tools/grade_page/export.py [Id ...]` writes the models of `assets/models/BeastsVoxel` and `pets.json` to `qa/grade_page/`; copy `index.html` there, then publish that folder (`index.html`, `pets.json`, `mottle.png`, `m/*.bin`) with `publish_files`.
- After a repair: export only that pet, publish `pets.json` and its `.bin`. The page then says "Changed, you gave 7" and shows his old note as a hint; a new grade starts clean. All of them are too much for one call: send the models in two halves, `pets.json` last. Keep his old grades in a file first (`qa/detail/grades<date>/grades.json`).
- Read the grades with `db_list`, collection `grades`.
