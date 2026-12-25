from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import urllib.request
from pathlib import Path

THESIS = Path(__file__).resolve().parents[1]
SPEC_DIR = THESIS / "data" / "evaluation" / "trait_oracle"
REPO = "docker/docs"
REFERENCE_PAGES = {
    "container-spec.md": "content/reference/compose-file/container-spec.md",
    "services.md": "content/reference/compose-file/services.md",
    "workload-spec.md": "content/reference/compose-file/workload-spec.md",
    "networks.md": "content/reference/compose-file/networks.md",
    "volumes.md": "content/reference/compose-file/volumes.md",
    "configs.md": "content/reference/compose-file/configs.md",
    "secrets.md": "content/reference/compose-file/secrets.md",
    "fragments.md": "content/reference/compose-file/fragments.md",
    "interpolation.md": "content/reference/compose-file/interpolation.md",
    "merge.md": "content/reference/compose-file/merge.md",
    "extension.md": "content/reference/compose-file/extension.md",
    "version-and-name.md": "content/reference/compose-file/version-and-name.md",
    "include.md": "content/reference/compose-file/include.md",
    "profiles.md": "content/reference/compose-file/profiles.md",
    "howto-extends.md": "content/manuals/compose/how-tos/multiple-compose-files/extends.md",
    "howto-include.md": "content/manuals/compose/how-tos/multiple-compose-files/include.md",
    "howto-profiles.md": "content/manuals/compose/how-tos/profiles.md",
}


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def vocabulary(ttl_path: Path) -> str:
    rows = []
    for block in re.split(r"\n\n+", ttl_path.read_text(encoding="utf-8")):
        if "owl:NamedIndividual" in block and re.search(r"csro:ContainerDeploymentTrait\b", block):
            label = re.search(r'rdfs:label "((?:[^"\\]|\\.)*)"', block)
            description = re.search(r'csro:description "((?:[^"\\]|\\.)*)"', block)
            rows.append(
                (
                    label.group(1) if label else None,
                    description.group(1) if description else "(no description)",
                )
            )
    assert all(label for label, _ in rows)
    rows.sort()
    lines = [
        "# Trait Vocabulary",
        "",
        "Each row is one trait that an analysis may report for a service: its identifier and its description.",
        "",
        "| Trait identifier | Description |",
        "|---|---|",
    ]
    lines += [f"| `{label}` | {description} |" for label, description in rows]
    return "\n".join(lines) + "\n", len(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--csro-ttl", type=Path, required=True)
    parser.add_argument("--docs-commit", default=None)
    args = parser.parse_args()

    commit = args.docs_commit or json.loads(fetch(f"https://api.github.com/repos/{REPO}/commits/main"))["sha"]
    package = args.workspace / "package"
    if package.exists():
        shutil.rmtree(package)
    (package / "compose_reference").mkdir(parents=True)
    (package / "engine_reference").mkdir()
    hashes = {}
    for name, path in REFERENCE_PAGES.items():
        data = fetch(f"https://raw.githubusercontent.com/{REPO}/{commit}/{path}")
        (package / "compose_reference" / name).write_bytes(data)
        hashes[f"compose_reference/{name}"] = sha(data)
    shutil.copyfile(SPEC_DIR / "engine_runtime_privilege.md", package / "engine_reference" / "runtime_privilege.md")
    hashes["engine_reference/runtime_privilege.md"] = sha((package / "engine_reference" / "runtime_privilege.md").read_bytes())

    text, count = vocabulary(args.csro_ttl)
    (package / "trait_vocabulary.md").write_text(text, encoding="utf-8", newline="\n")
    for name in ("key_list.md", "output_format.md", "author_rulings.md"):
        shutil.copyfile(SPEC_DIR / name, package / name)
    shutil.copyfile(SPEC_DIR / "writer_readme.md", args.workspace / "README.md")
    for rel in ("trait_vocabulary.md", "key_list.md", "output_format.md", "author_rulings.md"):
        hashes[rel] = sha((package / rel).read_bytes())
    hashes["README.md"] = sha((args.workspace / "README.md").read_bytes())

    manifest = {
        "docs_repository": REPO,
        "docs_commit": commit,
        "reference_pages": REFERENCE_PAGES,
        "ontology_file_sha256": sha(args.csro_ttl.read_bytes()),
        "trait_count": count,
        "files_sha256": hashes,
        "builder": "tools/build_trait_oracle_package.py",
    }
    (SPEC_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: manifest[k] for k in ("docs_commit", "trait_count")}))


if __name__ == "__main__":
    main()
