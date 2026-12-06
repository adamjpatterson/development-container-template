# Development Container Template

## Introduction

This Dev Container template sets up a container for coding agents and development tools. It provides a _baseline_ for agent isolation, not reproducible builds or strict sandboxing. See [Security](#security) for details.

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

### Set your Git identity (optional)

To seed your Git identity from the host, set `DEVCONTAINER_GIT_NAME` and `DEVCONTAINER_GIT_EMAIL` in the environment that launches VS Code before creating the container. Setup only fills in missing global Git settings. To change an identity already saved on the home volume, run `git config --global user.name "Your Name"` and `git config --global user.email "you@example.com"` inside the container.

### Launch the container

1. Install the Dev Containers extension
2. Open the project folder in VS Code
3. Run **Dev Containers: Reopen in Container** from the Command Palette.

### Move files

Copy files into the project folder on your host. The same folder is mounted as the workspace in the container.

## Development environment

Add system packages in the [Dockerfile](.devcontainer/Dockerfile) and rebuild the container.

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

Define each Python environment in a separate YAML file under `.devcontainer/environments/` and set its `name` in the file. Edit [dev.yaml](.devcontainer/environments/dev.yaml) to change the default environment's Python version or packages.

After each container is created, [post-create.sh](.devcontainer/post-create.sh) creates or updates the named environments. The environments are stored on the home volume and survive rebuilds. Updates do not prune extra packages.

### Node.js

After container creation, [post-create.sh](.devcontainer/post-create.sh) installs nvm and Node.js if needed. nvm and its installed Node.js versions live in `~/.nvm` on the home volume and survive rebuilds. Project-local npm packages live in the mounted project folder.

## Coding agent configuration

The template adds Codex and Claude Code as VS Code extensions through [devcontainer.json](.devcontainer/devcontainer.json). Configure and sign in to each agent from the VS Code window connected to the container.

## Persistent storage

VS Code bind-mounts your local project into the container, typically at `/workspaces/<project-folder>`. Changes you make there are saved directly to your host files and survive container rebuilds.

The named volume `${devcontainerId}-vscode-home` is mounted at `/home/vscode`.

### What survives a rebuild

| Location           | Mount type                     | What it contains                                                       |
| ------------------ | ------------------------------ | ---------------------------------------------------------------------- |
| The project folder | Bind mount of the host project | Source files and results saved in the workspace                        |
| `/home/vscode`     | Docker-managed named volume    | Conda environments, Node.js versions, Git settings, and user tool data |

## Security

Default agent access includes, but is not limited to:

- Editing host project files through the workspace bind mount
- Writing to the container’s persistent home volume
- Accessing the Internet

The container runs as the non-root `vscode` user by default. The template does not grant this user `sudo` access.

## Notes

- On Linux, `updateRemoteUserUID` in `devcontainer.json` updates the UID and GID of the `vscode` user in the container to match the host user. This helps the `vscode` user write to the host workspace folder.
