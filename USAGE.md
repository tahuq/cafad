# Using cafad

This usage guide shows how to run cafad on image metadata, from a one-off exposure guard check to a step in a CI job.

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

## Command-line options

| Option | Effect |
|---|---|
| `--first N` | check only the first N tags |
| `--json` | emit a JSON array of findings |
| `--from-stdin` | take input on standard input |
