# How the technology chart works

The chart answers one question. In what share of my public projects did the scanner find evidence of this tool or method?

## Reading a percentage

Count each eligible repository once for a given technology. Divide by the number of eligible repositories and round to one decimal place. A project can use several tools, so shares overlap. The chart highlights up to eight items per group, including PySpark when detected. Expand the profile table to see every detected tool and its project links.

## Evidence and limits

- The scanner reads public, owned, non-fork default branches. It skips the profile, empty projects, documentation-only repositories and common dependency directories.
- File extensions identify languages and dashboard formats. Python imports, notebook code cells and package declarations identify libraries. Project code is never executed.
- Embedded SQL and modelling methods use pattern matching. A package declaration or example can overstate usage. Aliases, unusual frameworks and code in unsupported formats can be missed.
- Workbook files count as Excel evidence. In mixed Python, SQL, R, Tableau or Power BI projects, the scanner also looks for Excel analysis indicators in the README to reduce false positives from input files.
- PostgreSQL, DAX and Power Query can use supporting documentation. The scanner does not inspect proprietary dashboard internals. The results describe project coverage, not proficiency.

## Refresh and recovery

Pushes to main and manual runs rescan all projects. The 15-minute schedule checks repository metadata. When something changes, it reuses results for projects with the same branch, push timestamp and size. Changes to the scanner invalidate the cache. A run that sees a truncated tree, an unrecoverable request error or a changing inventory stops before publication. The previous chart stays visible.

The date is the last published scan, not a heartbeat. Check [workflow runs](https://github.com/giridharreddygoddilla/giridharreddygoddilla/actions/workflows/technology.yml) for recent checks. Use **Run workflow** for a full rebuild.

Run `python3 -m unittest discover -s scripts -v` from the repository root to test without network access. To correct detection, add an example to the tests and adjust the rules in [technology.py](technology.py). The chart, cache and expandable table are generated together.
