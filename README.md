# Development Container Template

## Introduction

This Dev Container template was developed for running coding agents and development tools inside a container. It provides a _baseline_ for agent isolation, not reproducible builds or strict sandboxing. Agents can still edit host project files through the workspace bind mount, write to the container’s persistent home volume, and access the Internet.

The [development environment](#development-environment) table lists what’s included and where to configure it.

### Defaults

- Fedora Linux as the base image
- C and C++ build toolchain with GCC, Make, CMake, and pkg-config
- Conda for Python and its packages
- nvm for Node.js versions

## Requirements

- VS Code
- Dev Containers extension
- Docker running and accessible to your user

## Get started

Open the project folder in VS Code and run **Dev Containers: Reopen in Container** from the Command Palette.

## Development environment

| Area                                      | Included tools and packages                                                                                                                                   | Where to configure                                                                                                                     |
| ----------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Shell and system                          | Bash, Bash completion, CA certificates, curl, sudo, shadow-utils, findutils, procps-ng, hostname, which, util-linux, less, file, and the English UTF-8 locale | [Dockerfile](.devcontainer/Dockerfile)                                                                                                 |
| Git and networking                        | Git, GitHub CLI, OpenSSH clients, bind-utils, iproute, rsync                                                                                                  | [Dockerfile](.devcontainer/Dockerfile)                                                                                                 |
| Build and shell tooling                   | GCC (C and C++), Make, CMake, pkg-config, patch, patchutils, diffutils, ripgrep, jq, ShellCheck, dos2unix                                                     | [Dockerfile](.devcontainer/Dockerfile)                                                                                                 |
| Archives                                  | tar, gzip, bzip2, xz, zstd, unzip, zip                                                                                                                        | [Dockerfile](.devcontainer/Dockerfile)                                                                                                 |
| JavaScript                                | Node.js and npm, managed by nvm                                                                                                                               | [post-create.sh](.devcontainer/post-create.sh)                                                                                         |
| Python and notebooks                      | Miniconda, Python 3.14, pip, Jupyter, ipykernel, ipywidgets, tqdm                                                                                             | [Dockerfile](.devcontainer/Dockerfile) (Miniconda), [environments/dev.yaml](.devcontainer/environments/dev.yaml) (Python and packages) |
| Data analysis                             | NumPy, SciPy, scikit-learn, statsmodels, pandas, openpyxl, xlrd, PyArrow                                                                                      | [environments/dev.yaml](.devcontainer/environments/dev.yaml)                                                                           |
| Visualization and export                  | Matplotlib, Plotly, Altair, seaborn, Kaleido, vl-convert-python, Chromium                                                                                     | [Dockerfile](.devcontainer/Dockerfile) (Chromium), [environments/dev.yaml](.devcontainer/environments/dev.yaml) (Python packages)      |
| SQL and web data                          | DuckDB, SQLAlchemy, Requests, Beautiful Soup 4, lxml                                                                                                          | [environments/dev.yaml](.devcontainer/environments/dev.yaml)                                                                           |
| Documents and images                      | Pillow, pypdf, python-docx, PyYAML                                                                                                                            | [environments/dev.yaml](.devcontainer/environments/dev.yaml)                                                                           |
| Python formatting, testing, and packaging | Black, Ruff, pytest, pytest-cov, python-build                                                                                                                 | [environments/dev.yaml](.devcontainer/environments/dev.yaml)                                                                           |
| VS Code extensions                        | Prettier, Black Formatter, Claude Code, Codex, Jupyter, Pylance, Python                                                                                       | [devcontainer.json](.devcontainer/devcontainer.json)                                                                                   |

## Language runtimes

### Python

Edit [dev.yaml](.devcontainer/environments/dev.yaml) to change the default Python version or packages. After each container is created, [post-create.sh](.devcontainer/post-create.sh) creates or updates the Conda environments declared in `.devcontainer/environments`. It doesn't prune extra packages so changes to the environment will survive rebuilds.

The environments live in `$HOME/.conda/envs/` on the home volume, so environments persist across rebuilds.

### Node.js

After container creation, [post-create.sh](.devcontainer/post-create.sh) installs nvm and Node.js if needed. nvm and its installed Node.js versions live in `~/.nvm` on the home volume and survive rebuilds. Project-local npm packages live in the mounted project folder.

## Coding agent configuration

The template adds both agents as VS Code extensions through [devcontainer.json](.devcontainer/devcontainer.json).

To use your host's configuration and authentication files, add the entries you need to the existing `mounts` array in `devcontainer.json` (see below). Keep the existing `/home/vscode` volume entry and add only mounts whose source files exist on your host.

### Codex

Mount `config.toml` to reuse your host settings. It is read-only inside the container. If Codex uses file-based authentication on your host, you can also mount `auth.json`. That file is writable, so changes made to it inside the container affect the host file.

```json
"source=${localEnv:HOME}/.codex/config.toml,target=/home/vscode/.codex/config.toml,type=bind,readonly",
"source=${localEnv:HOME}/.codex/auth.json,target=/home/vscode/.codex/auth.json,type=bind"
```

### Claude Code

Mount `settings.json` to reuse your host settings. It is read-only inside the container. If your host stores Claude Code sign-in credentials in `.credentials.json`, you can also mount that file. It is writable, so changes inside the container affect the host file.

```json
"source=${localEnv:HOME}/.claude/settings.json,target=/home/vscode/.claude/settings.json,type=bind,readonly",
"source=${localEnv:HOME}/.claude/.credentials.json,target=/home/vscode/.claude/.credentials.json,type=bind"
```

## Persistent storage

VS Code bind-mounts your local project into the container, typically at `/workspaces/<project-folder>`. Changes you make there are saved directly to your host files and survive container rebuilds.

The named volume `${devcontainerId}-vscode-home` is mounted at `/home/vscode`.

### What survives a rebuild

| Location           | Mount type                     | What it contains                                                       |
| ------------------ | ------------------------------ | ---------------------------------------------------------------------- |
| The project folder | Bind mount of the host project | Source files and results saved in the workspace                        |
| `/home/vscode`     | Docker-managed named volume    | Conda environments, Node.js versions, Git settings, and user tool data |

## Notes

- On Linux, `updateRemoteUserUID` in `devcontainer.json` updates the UID and GID of the `vscode` user in the container to match the host user. This helps the `vscode` user write to the host workspace folder.
