# Working in this repository

This repository configures a Fedora development container; it has no application
build. Keep the Dockerfile package inventory and setup instructions in README.md
consistent with configuration changes.

## Python

Use `conda run --no-capture-output -n python3.14 python ...` for Python commands.
The default command-line Python may belong to Conda's base environment. VS Code's
configured interpreter is `/home/vscode/.conda/envs/python3.14/bin/python`.
Manage shared dependencies in `.devcontainer/environments/python3.14.yaml`.

## Validation

Run from the repository root:

```bash
shellcheck .devcontainer/*.sh
for script in .devcontainer/*.sh; do bash -n "$script" || exit 1; done
git diff --check
bash .devcontainer/verify.sh
```

The verification script checks installed packages, shell initialization, Python
dependencies, Jupyter kernel execution, and chart exports. It creates temporary
files and removes them afterward. It needs a configured container and does not
install packages or access credentials. A full image rebuild requires a container
engine on the host.

## Container conventions

- `post-create.sh` updates every environment YAML and resolves paths from its location.
- Preserve the persistent home and existing user settings.
- Keep nvm outside the persistent home; its startup hook must also work with an
  existing `.bashrc` that does not source `/etc/bashrc`.
- Do not print mounted authentication files or include credentials in checks.
- Authentication mounts are opt-in; keep the default configuration usable without
  host Codex or Claude files.

## Repository knowledge graph

At the start of every session in this repository, you must read
[KNOWLEDGE.ttl](KNOWLEDGE.ttl) in full before beginning any task. It is the catalog
for the modular graph in [.knowledge/](.knowledge/). Read the modules relevant to
the task and their `cat:requires` dependencies before working. `cat:related`
modules offer optional context. Follow source links and check the actual files
before making changes.

If the catalog or a required module is missing or unreadable, report the problem
before proceeding.

Update the graph when configuration changes affect its claims. Keep agent
instructions in this Markdown file, module descriptions in `KNOWLEDGE.ttl`, and
graph statements in `.knowledge/*.ttl`. Validate the catalog and each module from
the repository root:

```bash
conda run --no-capture-output -n python3.14 python .agents/skills/semantic-knowledge-graph-codex/scripts/validate_graph.py KNOWLEDGE.ttl
for graph in .knowledge/*.ttl; do
    conda run --no-capture-output -n python3.14 python .agents/skills/semantic-knowledge-graph-codex/scripts/validate_graph.py "$graph" || exit 1
done
```

Check that catalog module links and dependencies resolve. Shared vocabulary is
defined in `.knowledge/vocabulary.ttl`; the validator does not load dependencies
automatically.
