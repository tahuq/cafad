# cafad

cafad exists because exposure guard on image metadata kept going wrong in our scripts.

Exposure guard checks for image metadata (python, single file, no dependencies)


## Documentation

- [Usage guide](./USAGE.md): commands, flags and exit codes
- [Design notes](./DESIGN.md): scope and the decisions behind the output format
- [FAQ](./FAQ.md): common questions about exposure guard
- [Changelog](./CHANGELOG.md): what changed in each release
- [Examples](./EXAMPLES.md): sample inputs and the reports they produce
- [Releases](https://github.com/tahuq/cafad/releases) and [wiki](https://github.com/tahuq/cafad/wiki)

## Quick start

```sh
python -m cafad sample.exif
```

From code:

```python
from main import run

code = run(["--apply", "sample.exif"])
raise SystemExit(code)
```

Returns 0 if nothing was found, 1 if any check failed, 2 if the input could not be read.

## The problem

Edge cases drive this project. Example one: EXIF orientation means stored pixels may be rotated relative to display. Example two: resizing tools often drop metadata silently.

## Setup

```sh
pip install git+https://github.com/tahuq/cafad
```

Zero dependencies; requires Python 3.10 or newer.

## Checks

- EXIF date-times have no time zone unless the offset tags are present.
- Metadata can leak location and device details when images are shared.
- GPS coordinates in EXIF are rationals in degrees, minutes and seconds.

## Command-line options

| Option | Effect |
|---|---|
| `--first N` | check only the first N tags |
| `--json` | emit a JSON array of findings |
| `--from-stdin` | take input on standard input |

## Not supported

Pathological inputs may be slow; correctness wins.

## Common questions

**Why not a full framework?**
This is meant to be dropped into a script without adding a dependency tree.

**Does it touch the original image metadata?**
Never. Fixes, if requested, go to a new file.

**Large inputs?**
It reads tags incrementally, so memory use stays low.


## Reporting issues

Open an issue with the smallest tag that shows the problem.

## Reference

EXIF orientation means stored pixels may be rotated relative to display. Resizing tools often drop metadata silently. EXIF date-times have no time zone unless the offset tags are present. Metadata can leak location and device details when images are shared. GPS coordinates in EXIF are rationals in degrees, minutes and seconds. XMP and IPTC can hold conflicting values for the same field.

## Example run

```
[OK] cafad tag=1 EXIF orientation means stored pixels may be rotated relative
[WARN] cafad tag=2 resizing tools often drop metadata silently
[WARN] cafad tag=3 EXIF date-times have no time zone unless the offset tags are
[WARN] cafad tag=4 metadata can leak location and device details when images ar
[OK] cafad tag=5 GPS coordinates in EXIF are rationals in degrees, minutes an
[FIXABLE] cafad tag=6 XMP and IPTC can hold conflicting values for the same field
[WARN] cafad tag=7 EXIF orientation means stored pixels may be rotated relative
[WARN] cafad tag=8 resizing tools often drop metadata silently
[WARN] cafad tag=9 EXIF date-times have no time zone unless the offset tags are
```

## How it is tested

Tests run every check against small inputs and compare the result with a golden file. Regressions get a new golden file.

## Principles

Unclear input is flagged rather than interpreted. Fails closed; options open it up. Everything is a command-line option.

## Releases

- 0.1.0 published as a GitHub release.
