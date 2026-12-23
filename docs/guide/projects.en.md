---
seo_title: ModbusReader projects and files — .mbproj, .json maps, dashboards
description: What a ModbusReader project (.mbproj) holds — link settings, the register map, dashboards; how it differs from a standalone .json map; which other files the app writes.
---

# Projects and files

## The `.mbproj` project

A **project** is one file per site or device. It holds:

- the **link settings** — port, baud rate, parity, stop bits, device address,
  poll period, timeout, delays and byte order;
- the **register map**;
- **every dashboard** with its widgets and wires;
- the window layout — which page was open, log height, trend panel width.

Open a project and the app is ready for that device: just press
**Connect**.

| Action | Keys |
|---|---|
| New project | ++ctrl+n++ |
| Open project | ++ctrl+o++ |
| Save project | ++ctrl+s++ |

The project menu opens when you click its name in the window header: it also
has **Save project as…**, **Recent projects**, and opening or creating a
standalone map. **New project** closes the current map and dashboards but
keeps the link settings.

Projects open and save in the **Projects** folder next to the program (next
to the exe for the portable build); the demo project lives there too. On
start-up the app reopens the project or map you worked with last time
(**Settings → General → Startup**). The installer associates `.mbproj` with
the app, so a project opens on double-click.

## The `.json` map

A **register map** is a standalone file with just the register list — no
link settings, no dashboards. It is the thing to share: one map per device
model, as many projects using it as there are sites. The format is in
[Map editor](map-editor.md#file-format).

| Action | Keys |
|---|---|
| New map | ++ctrl+shift+n++ |
| Open map | ++ctrl+shift+o++ |

If you open a map file as a project, the app notices and opens it as a map.

## Other files

| File | From | Contents |
|---|---|---|
| `.mbdash` | [Dashboard](dashboard.md) → Save dashboard to file… | One dashboard — to move it to another project |
| `.mbsnap` | [Snapshots](snapshots.md) → Save… | Every register value at snapshot time |
| `.csv` | [Logger](logger.md) | Logged values: a row per instant, a column per register |
| `.csv`, `.xlsx` | [Macros](macros.md) → CSV / XLSX | A macro's results table |
| `.py` | [Macros](macros.md) → Save | The macro text |
| `.txt` | Transaction log → Save log… | The transaction log |

Every ModbusReader format is text (JSON or CSV): readable, diffable and fine
to keep in version control.

## Working with projects after 26.10.4

The default path for new projects is `Projects/Name/Name.mbproj`. Scripts go
in the adjacent `macros/` folder and result tables in `results/`. For a loose
project file, the app creates a folder under `Projects/.project-data/` based
on the file's full path. Open the macro file picker to see its location.
To move a project, you can save it in a folder with the same name and move
both data folders alongside it.

If you used a development build, a loose project's data may still be in
`Projects/Name/`. Open an existing script through the file picker or copy
files to the new folder after checking which project they belong to.

Opening a project with different connection settings stops polling. A
project change also clears watch values and chart history.

To check a hand-built map, dashboard and scripts, run `python tools/check_project.py "path/to/project.mbproj"` from the source tree. [Format guide and examples](https://github.com/Mercurrial/ModbusReader/blob/main/AI_GUIDE.md).
