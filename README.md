# mdtoc-refresher

A small Python tool that keeps a Markdown table of contents in sync with the headings around it. It edits only the lines between two marker comments, so the rest of the file stays untouched.

The code uses only the standard library and is meant to be easy to read and extend.

## Quick start

Run the checker from the repository root:

```sh
python src/mdtoc.py README.md --check
```

To rewrite the block in place:

```sh
python src/mdtoc.py README.md
```

A typical document looks like this:

```markdown
# Notes

<!-- toc -->
<!-- tocstop -->

## First topic
## Second topic
```

After a refresh, the marker block contains links:

```markdown
<!-- toc -->
- [Notes](#notes)
  - [First topic](#first-topic)
  - [Second topic](#second-topic)
<!-- tocstop -->
```

## Options

| Flag | Default | What it does |
| --- | --- | --- |
| `--check` | off | Return exit code 1 when the block is stale. |
| `--max-level N` | `3` | Include headings from level 1 up to N. |
| `--start-marker TEXT` | `<!-- toc -->` | Change the opening marker line. |
| `--end-marker TEXT` | `<!-- tocstop -->` | Change the closing marker line. |
| `--quiet` | off | Suppress success messages. |

The positional argument is the Markdown file to read. The command does not need network access and does not modify files when `--check` is used.

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | The file is current, or it was updated successfully. |
| `1` | `--check` found a stale table of contents. |
| `2` | The file could not be read, a marker is missing, or the markers are out of order. |

## Tests

```sh
python -m unittest discover -s tests -v
```
