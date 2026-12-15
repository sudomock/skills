#!/usr/bin/env python3
"""Build skills/sudomock/ from the published SudoMock skill.md.

The source file carries the skill and its references in one document: the
part before the first "## references/<name>.md" heading is SKILL.md, and each
such section becomes references/<name>.md. Bytes are copied as they are; only
the heading line and the blank lines around it are left out, and the script
fails unless joining the parts gives back the source exactly.

  sync_skill.py split SOURCE OUT_DIR   write SKILL.md and references/ into OUT_DIR
  sync_skill.py check SOURCE OUT_DIR   exit 1 when OUT_DIR differs from SOURCE
  sync_skill.py bump REPO_ROOT         raise the patch version in every manifest
  sync_skill.py verify INDEX_URL OUT_DIR
      fetch the skill the live index lists, confirm its sha256 matches the
      index digest, then check OUT_DIR against it
"""
import hashlib
import json
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request

MARKER = re.compile(r"## references/([a-z0-9][a-z0-9-]*)\.md")
POINTER = re.compile(r"references/([a-z0-9][a-z0-9-]*)\.md")
MANIFESTS = (
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".codex-plugin/plugin.json",
    ".cursor-plugin/plugin.json",
)


def split(source: str) -> dict:
    lines = source.splitlines(keepends=True)
    fence = False
    marks = []
    for i, line in enumerate(lines):
        bare = line.rstrip("\n")
        if bare.startswith("```") or bare.startswith("~~~"):
            fence = not fence
        elif not fence:
            m = MARKER.fullmatch(bare)
            if m:
                marks.append((i, m.group(1)))
    if not marks:
        sys.exit("no '## references/<name>.md' section in the source")
    files = {"SKILL.md": "".join(lines[: marks[0][0]]).rstrip("\n") + "\n"}
    for n, (start, name) in enumerate(marks):
        end = marks[n + 1][0] if n + 1 < len(marks) else len(lines)
        body = "".join(lines[start + 1 : end]).strip("\n") + "\n"
        files[f"references/{name}.md"] = body
    rebuilt = "\n".join(
        [files["SKILL.md"]]
        + [f"## references/{name}.md\n\n{files[f'references/{name}.md']}" for _, name in marks]
    )
    if rebuilt != source:
        sys.exit("the parts do not join back into the source; fix the source layout")
    for path, text in files.items():
        for ref in POINTER.findall(text):
            if f"references/{ref}.md" not in files:
                sys.exit(f"{path} points to references/{ref}.md, which the source does not carry")
    return files


NAME = re.compile(r"(SKILL|references/[a-z0-9][a-z0-9-]*)\.md")


def write(files: dict, out: pathlib.Path) -> None:
    root = out.resolve()
    for path in files:
        target = (out / path).resolve()
        if not NAME.fullmatch(path) or root not in target.parents:
            sys.exit(f"refusing to write {path}: it is not SKILL.md or references/<name>.md inside {out}")
    refs = out / "references"
    refs.mkdir(parents=True, exist_ok=True)
    for old in refs.glob("*.md"):
        if f"references/{old.name}" not in files:
            old.unlink()
    for path, text in files.items():
        (out / path).write_bytes(text.encode("utf-8"))


def differs(files: dict, out: pathlib.Path) -> list:
    found = sorted(str(p.relative_to(out)) for p in out.rglob("*.md"))
    bad = [p for p in found if p not in files]
    for path, text in files.items():
        target = out / path
        if not target.is_file() or target.read_bytes() != text.encode("utf-8"):
            bad.append(path)
    return bad


def bump(root: pathlib.Path) -> str:
    docs = {p: json.loads((root / p).read_text()) for p in MANIFESTS}
    versions = {d["version"] for d in docs.values()}
    if len(versions) != 1:
        sys.exit(f"the manifests disagree on the version: {sorted(versions)}")
    major, minor, patch = (int(x) for x in versions.pop().split("."))
    new = f"{major}.{minor}.{patch + 1}"
    for path, doc in docs.items():
        doc["version"] = new
        (root / path).write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    return new


HOSTS = ("sudomock.com", "www.sudomock.com")


def trusted(url: str) -> str:
    """Only the SudoMock site over https, before and after any redirect."""
    parts = urllib.parse.urlparse(url)
    if parts.scheme != "https" or parts.hostname not in HOSTS:
        sys.exit(f"refusing to fetch {url}: only https://sudomock.com is trusted")
    return url


def fetch(url: str) -> bytes:
    trusted(url)
    # A fresh query string so a cached copy of one file is not compared
    # with a newer copy of the other.
    sep = "&" if "?" in url else "?"
    req = urllib.request.Request(
        f"{url}{sep}fresh={int(time.time())}",
        headers={"Cache-Control": "no-cache", "User-Agent": "sudomock-skills-verify"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        trusted(res.geturl())
        return res.read()


def published(index_url: str) -> str:
    index = json.loads(fetch(index_url))
    entry = next(s for s in index["skills"] if s["name"] == "sudomock")
    body = fetch(urllib.parse.urljoin(index_url, entry["url"]))
    digest = "sha256:" + hashlib.sha256(body).hexdigest()
    if digest != entry["digest"]:
        sys.exit(f"the live skill.md hashes to {digest}, the index says {entry['digest']}")
    print(f"live index digest {digest} matches the live skill.md")
    return body.decode("utf-8")


def main() -> None:
    cmds = ("split", "check", "bump", "verify")
    if len(sys.argv) < 3 or sys.argv[1] not in cmds:
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "bump":
        print(bump(pathlib.Path(sys.argv[2])))
        return
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    if cmd == "verify":
        source = published(sys.argv[2])
    else:
        source = pathlib.Path(sys.argv[2]).read_bytes().decode("utf-8")
    files = split(source)
    out = pathlib.Path(sys.argv[3])
    if cmd == "split":
        write(files, out)
        return
    bad = differs(files, out)
    if bad:
        sys.exit("out of step with the source: " + ", ".join(bad))
    print("in step with the source: " + ", ".join(sorted(files)))


if __name__ == "__main__":
    main()
