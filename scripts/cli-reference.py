#!/usr/bin/env python3
"""Write src/content/docs/reference/cli.mdx from `--help`.

Usage: python3 scripts/cli-reference.py [LAPLACE] [LAPLACE_SAMPLE]

Both binaries default to the ones on PATH. Run it with the binaries of the
release the site documents. Every command must be assigned to a group in
GROUPS: a new command that is not fails the script, so none is left out.
"""

import re
import subprocess
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src/content/docs/reference/cli.mdx"

# (title, intro, commands). A command is its words after `laplace`.
GROUPS = [
    ("Building a model",
     "Run in the project folder, next to `laplace.toml`.",
     ["build", "posterior"]),
    ("Dependencies",
     "These change `laplace.toml` and `laplace.lock`, or install what the lock pins.",
     ["add", "update", "remove", "install"]),
    ("Finding and reading packages", "",
     ["search", "info", "doc"]),
    ("Writing a package",
     "Run in the package's own folder.",
     ["init", "new library", "new kernel", "new model", "test", "release", "publish", "yank"]),
    ("Sampling",
     "These need the separate `laplace-sample` program. "
     "[Installation](/start/installation/#custom-samplers) explains how to install it.",
     ["sample", "sampler check", "sampler doc", "sampler list", "sampler test",
      "sampler test-models", "sampler emit-jax"]),
    ("The compiler itself", "",
     ["version", "self-update"]),
    ("Package index maintenance",
     "For the people and the automatic checks that run the package index. "
     "You do not need them to use or publish packages.",
     ["registry check", "registry new-entry"]),
]

# Commands that only group others: their own page section would be empty.
PARENTS = {"new", "sampler", "registry"}


def run(binary, args):
    return subprocess.run([binary, *args, "--help"], capture_output=True,
                          text=True, check=True).stdout


def subcommands(text):
    m = re.search(r"\nCommands:\n(.*?)(?:\n\n|\Z)", text, re.S)
    if not m:
        return []
    return [l.split()[0] for l in m.group(1).splitlines()
            if re.match(r"  \S", l) and l.split()[0] != "help"]


def walk(binary, path, out):
    text = run(binary, path)
    out[" ".join(path)] = text
    for c in subcommands(text):
        walk(binary, path + [c], out)


def sections(text):
    """Description, usage, and {section title: [(name, help)]}."""
    lines = text.splitlines()
    desc = []
    i = 0
    while i < len(lines) and not lines[i].startswith("Usage:"):
        desc.append(lines[i])
        i += 1
    usage = lines[i][len("Usage: "):].strip()
    out = {}
    title = None
    for l in lines[i + 1:]:
        if re.match(r"^\S.*:$", l):
            title = l[:-1]
            out[title] = []
        elif title and re.match(r"^ {2,6}\S", l):
            parts = re.split(r"\s{2,}", l.strip(), maxsplit=1)
            out[title].append([parts[0], parts[1] if len(parts) > 1 else ""])
        elif title and l.startswith("          ") and out[title]:
            entry = out[title][-1]
            entry[1] = (entry[1] + " " + l.strip()).strip()
    return " ".join(d.strip() for d in desc if d.strip()), usage, out


def sentence(text):
    text = text.strip()
    if text and not re.search(r"[.)\]`]$", text):
        text += "."
    return text


def mdx(text):
    """Escape what MDX would read as JSX or expressions, outside `code`."""
    parts = text.split("`")
    for k in range(0, len(parts), 2):
        parts[k] = (parts[k].replace("<", "&lt;").replace(">", "&gt;")
                    .replace("{", "&#123;").replace("}", "&#125;").replace("|", "\\|"))
    for k in range(1, len(parts), 2):
        parts[k] = parts[k].replace("|", "\\|")
    return "`".join(parts)


def section(command, text):
    desc, usage, secs = sections(text)
    usage = re.sub(r"^laplace-sample\b", "laplace", usage)
    out = [f"### `laplace {command}`", "", mdx(sentence(desc)), "", "```sh", usage, "```", ""]
    rows = []
    for title in ("Arguments", "Options"):
        for name, help_ in secs.get(title, []):
            if name in ("-h, --help", "-V, --version"):
                continue
            rows.append(f"| `{name}` | {mdx(sentence(help_))} |")
    if rows:
        out += ["| | |", "| --- | --- |", *rows, ""]
    return out


def main():
    laplace = sys.argv[1] if len(sys.argv) > 1 else "laplace"
    sampler = sys.argv[2] if len(sys.argv) > 2 else "laplace-sample"
    helps = {}
    walk(laplace, [], helps)
    sampled = {}
    walk(sampler, [], sampled)
    # `laplace sample`, `laplace sampler ...` and `laplace new ...` are
    # forwarded to laplace-sample.
    for k, v in sampled.items():
        if k:
            helps[k] = v
    version = subprocess.run([laplace, "--version"], capture_output=True,
                             text=True, check=True).stdout.strip()
    version = re.sub(r" \(.*\)$", "", version)  # a dev build's commit

    commands = {k for k in helps if k and k not in PARENTS}
    grouped = {c for _, _, cs in GROUPS for c in cs}
    missing = sorted(commands - grouped)
    unknown = sorted(grouped - commands)
    if missing or unknown:
        sys.exit(f"cli-reference.py: not in GROUPS: {missing}; no such command: {unknown}")

    out = [
        "---",
        'title: "CLI reference"',
        'description: "Every laplace command and option."',
        "---",
        "",
        "{/* Generated by scripts/cli-reference.py from `--help`. Do not edit by hand. */}",
        "",
        f"Every command and option of `{version}`, taken from its `--help`. For the version you",
        "have installed, run `laplace --help`, or `laplace <command> --help` for one command.",
        "",
    ]
    for title, intro, cs in GROUPS:
        out += [f"## {title}", ""]
        if intro:
            out += [intro, ""]
        for c in cs:
            out += section(c, helps[c])
    OUT.write_text("\n".join(out).rstrip() + "\n")
    print(f"wrote {OUT} ({version})")


if __name__ == "__main__":
    main()
