# Development Container Template

## Introduction

This Dev Container template runs coding agents and development tools inside a container. Agents can edit host project files through the workspace bind mount.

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
- x86-64 or ARM64 container build

## Get started

Open the project folder in VS Code and run **Dev Containers: Reopen in Container** from the Command Palette.

## Development environment

| Area                                      | Included tools and packages                                                                                                                                   | Where to configure                                                                                                        |
| ----------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| Shell and system                          | Bash, Bash completion, CA certificates, curl, sudo, shadow-utils, findutils, procps-ng, hostname, which, util-linux, less, file, and the English UTF-8 locale | [Dockerfile](.devcontainer/Dockerfile)                                                                                    |
| Git and networking                        | Git, GitHub CLI, OpenSSH clients, bind-utils, iproute, rsync                                                                                                  | [Dockerfile](.devcontainer/Dockerfile)                                                                                    |
| Build and shell tooling                   | GCC (C and C++), Make, CMake, pkg-config, patch, patchutils, diffutils, ripgrep, jq, ShellCheck, dos2unix                                                     | [Dockerfile](.devcontainer/Dockerfile)                                                                                    |
| Archives                                  | tar, gzip, bzip2, xz, zstd, unzip, zip                                                                                                                        | [Dockerfile](.devcontainer/Dockerfile)                                                                                    |
| JavaScript                                | Node.js and npm, managed by nvm                                                                                                                               | [Dockerfile](.devcontainer/Dockerfile)                                                                                    |
| Python and notebooks                      | Miniconda, Python 3.14, pip, Jupyter, ipykernel, ipywidgets, tqdm                                                                                             | [Dockerfile](.devcontainer/Dockerfile) (Miniconda), [dev.yaml](.devcontainer/environments/dev.yaml) (Python and packages) |
| Data analysis                             | NumPy, SciPy, scikit-learn, statsmodels, pandas, openpyxl, xlrd, PyArrow                                                                                      | [dev.yaml](.devcontainer/environments/dev.yaml)                                                                           |
| Visualization and export                  | Matplotlib, Plotly, Altair, seaborn, Kaleido, vl-convert-python, Chromium                                                                                     | [Dockerfile](.devcontainer/Dockerfile) (Chromium), [dev.yaml](.devcontainer/environments/dev.yaml) (Python packages)      |
| SQL and web data                          | DuckDB, SQLAlchemy, Requests, Beautiful Soup 4, lxml                                                                                                          | [dev.yaml](.devcontainer/environments/dev.yaml)                                                                           |
| Documents and images                      | Pillow, pypdf, python-docx, PyYAML                                                                                                                            | [dev.yaml](.devcontainer/environments/dev.yaml)                                                                           |
| Python formatting, testing, and packaging | Black, Ruff, pytest, pytest-cov, python-build                                                                                                                 | [dev.yaml](.devcontainer/environments/dev.yaml)                                                                           |
| VS Code extensions                        | Prettier, Black Formatter, Claude Code, Codex, Jupyter, Pylance, Python                                                                                       | [devcontainer.json](.devcontainer/devcontainer.json)                                                                      |

## Language runtimes

### Python

Edit [dev.yaml](.devcontainer/environments/dev.yaml) to change the default Python version or packages. After each container is created, [post-create.sh](.devcontainer/post-create.sh) creates or updates the Conda environments declared in `.devcontainer/environments` without pruning extra packages.

The environments live in `$HOME/.conda/envs/` on the home volume, so they persist across rebuilds. You can add packages without rebuilding the image.

### Node.js

Node.js is managed by `nvm`. The image provides the default Node.js version. Project-local npm packages survive rebuilds when installed in the mounted project folder. Node.js versions added through `nvm` do not.

## Coding agent configuration

The template adds both agents as VS Code extensions through [devcontainer.json](.devcontainer/devcontainer.json). It does not install standalone CLI tools separately.

To reuse host files, add the entries you need to the existing `mounts` array in `devcontainer.json`. Keep the `/home/vscode` volume entry and make sure each source file exists on your host. Then run **Dev Containers: Rebuild Container** from the Command Palette.

### Codex

Mount `config.toml` to reuse your host settings. It is read-only inside the container. If Codex uses file-based authentication on your host, you can also mount `auth.json`. That file is writable, so changes made to it inside the container affect the host file.

```json
"source=${localEnv:HOME}/.codex/config.toml,target=/home/vscode/.codex/config.toml,type=bind,readonly",
"source=${localEnv:HOME}/.codex/auth.json,target=/home/vscode/.codex/auth.json,type=bind"
```

### Claude Code

Sign in to Claude Code from the container window. If your host already stores Claude Code credentials in `~/.claude/.credentials.json`, you can mount that file instead. The mount is writable, so changes made to the file inside the container affect the host file. On macOS, Claude Code normally uses Keychain, so there may be no file to mount. [Claude Code credential storage](https://code.claude.com/docs/en/authentication#credential-management)

```json
"source=${localEnv:HOME}/.claude/.credentials.json,target=/home/vscode/.claude/.credentials.json,type=bind"
```

## Persistent storage

VS Code bind-mounts your local project into the container, typically at `/workspaces/<project-folder>`. Changes you make there are saved directly to your host files and survive container rebuilds.

The named volume `${devcontainerId}-vscode-home` is mounted at `/home/vscode`.

### What survives a rebuild

| Location           | Mount type                     | What it contains                                     |
| ------------------ | ------------------------------ | ---------------------------------------------------- |
| The project folder | Bind mount of the host project | Source files and results saved in the workspace      |
| `/home/vscode`     | Docker-managed named volume    | Conda environments, Git settings, and user tool data |
