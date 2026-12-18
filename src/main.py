"""cafad: exposure guard.

Reads a text dump of image metadata, one ``Name: value`` tag per line, and
checks the exposure tags ExposureTime, FNumber, ISO and ExposureCompensation.
OK: valid (or not an exposure tag). FIXABLE: valid once a unit or prefix is
stripped (``f/2.8``, ``ISO 200``, ``1/250 s``). WARN: zero, negative, out of
range or not a number.

>>> check("ExposureTime: 1/250")
('OK', 'ExposureTime: 1/250')
>>> check("ExposureTime: 1/250 s")
('FIXABLE', 'ExposureTime: 1/250')
>>> check("ExposureTime: 0")[0]
'WARN'
>>> check("FNumber: f/2.8")
('FIXABLE', 'FNumber: 2.8')
>>> check("FNumber: 0")[0], check("FNumber: wide")[0]
('WARN', 'WARN')
>>> check("ISO: ISO 400")
('FIXABLE', 'ISO: 400')
>>> check("ISO: -100")[0]
'WARN'
>>> check("ExposureCompensation: -1/3")[0]
'OK'
>>> check("ExposureCompensation: 0.7 EV")
('FIXABLE', 'ExposureCompensation: 0.7')
>>> check("Make: Acme")
('OK', 'Make: Acme')
>>> import tempfile, os
>>> p = os.path.join(tempfile.mkdtemp(), "t.exif")
>>> _ = open(p, "w").write("# dump\\nMake: Acme\\nFNumber: f/4\\nISO: 0\\nExposureTime: 1/60\\n")
>>> run([p])
[OK] cafad tag=1 Make: Acme
[FIXABLE] cafad tag=2 FNumber: f/4
[WARN] cafad tag=3 ISO: 0
[OK] cafad tag=4 ExposureTime: 1/60
1
>>> run(["--stop", p])
[OK] cafad tag=1 Make: Acme
[FIXABLE] cafad tag=2 FNumber: f/4
1
>>> run(["--first", "1", "--json", p])
[{"tag": 1, "status": "OK", "text": "Make: Acme"}]
0
>>> run(["--apply", "--no-output", p])
1
>>> open(p + ".fixed").read().splitlines()
['Make: Acme', 'FNumber: 4', 'ISO: 0', 'ExposureTime: 1/60']
>>> run([])
2
"""
import json
import re
import sys

VERSION = "0.3.6"
USAGE = "usage: cafad [--first N] [--json] [--from-stdin] [--apply] [--stop] [--no-output] FILE"
FRACTION = r"\d+(?:\.\d+)?(?:/\d+(?:\.\d+)?)?"


def _value(text):
    """Numeric value of '1/250' or '0.004', or None."""
    try:
        if "/" in text:
            a, b = text.split("/")
            return float(a) / float(b)
        return float(text)
    except (ValueError, ZeroDivisionError):
        return None


def check(line):
    """Return (status, line_after_fix) for one 'Name: value' tag."""
    name, sep, raw = line.partition(":")
    key, value = name.strip().lower(), raw.strip()
    if not sep:
        return "WARN", line
    patterns = {
        "exposuretime": (r"(%s)(?:\s*(?:s|sec|seconds))?" % FRACTION, lambda v: v > 0),
        "fnumber": (r"(?:[fF]/?\s*)?(%s)" % FRACTION, lambda v: 0 < v <= 128),
        "iso": (r"(?:ISO\s*)?(\d+)", lambda v: 1 <= v <= 10_000_000),
        "exposurecompensation": (r"([+-]?%s)(?:\s*EV)?" % FRACTION, lambda v: -10 <= v <= 10),
    }
    if key not in patterns:
        return "OK", line
    pattern, valid = patterns[key]
    m = re.fullmatch(pattern, value)
    num = _value(m.group(1).lstrip("+")) if m else None
    if num is None or not valid(num):
        return "WARN", line
    fixed = "%s: %s" % (name.strip(), m.group(1))
    return ("OK" if m.group(1) == value else "FIXABLE"), (line if m.group(1) == value else fixed)


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    as_json = apply = stop = quiet = use_stdin = False
    first, paths = None, []
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--json":
            as_json = True
        elif a == "--apply":
            apply = True
        elif a == "--stop":
            stop = True
        elif a == "--no-output":
            quiet = True
        elif a == "--from-stdin":
            use_stdin = True
        elif a == "--first":
            try:
                first = int(args.pop(0))
                assert first > 0
            except (IndexError, ValueError, AssertionError):
                print("cafad: --first needs a positive integer", file=sys.stderr)
                return 2
        elif a.startswith("--"):
            print("cafad: unknown option " + a, file=sys.stderr)
            return 2
        else:
            paths.append(a)
    if not use_stdin and len(paths) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        text = sys.stdin.read() if use_stdin else open(paths[0], encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as exc:
        print("cafad: cannot read input: %s" % exc, file=sys.stderr)
        return 2
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    findings, fixed, failed = [], [], 0
    for n, line in enumerate(lines[:first], 1):
        status, new = check(line)
        fixed.append(new)
        failed += status != "OK"
        findings.append({"tag": n, "status": status, "text": line[:70]})
        if not quiet and not as_json:
            print("[%s] cafad tag=%d %s" % (status, n, line[:70]))
        if stop and status != "OK":
            break
    if as_json and not quiet:
        print(json.dumps(findings))
    if apply and not use_stdin:
        with open(paths[0] + ".fixed", "w", encoding="utf-8") as fh:
            fh.write("".join(l + "\n" for l in fixed))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
