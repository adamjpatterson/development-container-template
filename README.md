# Fedora development container

Use this template to work on Python scripts, Jupyter notebooks, data analysis,
and Node.js projects in VS Code. It provides Python 3.14 with common analysis and
document libraries, Node.js and npm, Git and GitHub CLI, native build tools, and
Chromium for exporting Plotly charts.

The tools run inside a Fedora 44 container. Your project files remain in the
folder you open in VS Code; you do not need to install Python or Node on your host.

## Get started

Before you begin, install VS Code, its **Dev Containers** extension, and a
Docker-compatible container engine. Make sure the engine is running and accessible
to your user. Allow time and disk space for the first build: it downloads system
packages, Chromium, and a substantial Python environment.

1. Clone this repository and open its folder in VS Code. To use the configuration
   with an existing project, copy the `.devcontainer` folder into that project's
   root. Review and merge any existing container configuration rather than
   replacing it.
2. Open the Command Palette and run **Dev Containers: Reopen in Container**.
3. Wait for the image build and environment setup to finish. Initial setup can
   take several minutes. If setup reports an error, resolve it before continuing.
4. Open a new terminal in the container window. From the project root, run:

   ```bash
   bash .devcontainer/verify.sh
   ```

A successful check ends with `Verification passed`. It checks installed tools,
starts a Jupyter kernel, and exports sample charts. The sample files are temporary.
You can now open a script or notebook and start working.

All terminal commands below run **inside the container**, from the project root,
unless explicitly labeled as host commands.

## Work with Python and notebooks

For an interactive terminal session, activate the environment:

```bash
conda activate python3.14
python --version
```

For scripts and automation, select it explicitly:

```bash
conda run --no-capture-output -n python3.14 python your_script.py
```

Without activation, the terminal may use Conda's base Python, which does not
contain the project's analysis libraries. VS Code is configured to use
`/home/vscode/.conda/envs/python3.14/bin/python`.

For a notebook, open the kernel picker and select the Python 3.14 environment.
The environment includes ipywidgets; confirm interactive widget behavior in the
notebook itself. The verification script checks widget creation, but cannot check
the VS Code user interface.

Included libraries cover numerical and statistical analysis, spreadsheets,
Parquet, local SQL, HTTP/HTML, PDF and Word processing, images, charts, formatting,
linting, and testing. Plotly uses Kaleido and the installed Chromium browser to
export PNG, SVG, and PDF files.

### Add Python packages

Add dependencies to `.devcontainer/environments/python3.14.yaml`, then run:

```bash
bash .devcontainer/post-create.sh
bash .devcontainer/verify.sh
```

You do not need to rebuild the image for Python dependency changes. Record
packages you rely on in the YAML so they are available when the environment is
recreated. Updates use `--prune`, so packages removed from the specification may
also be removed from the environment.

## Work with Node.js

Node and npm are available immediately:

```bash
node --version
npm --version
```

Interactive Bash terminals also provide nvm for installing and selecting other
Node versions. An `nvm use` selection applies to the current shell. To change the
version built into the container, edit `NODE_VERSION` in the Dockerfile and rebuild.

## Set your Git identity

Setup preserves your existing global Git name and email in the container.
To set or change them, run:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

No personal identity is supplied by the template. For automated setup, you can
instead set these optional variables **on the host**, before launching VS Code:

```bash
export DEVCONTAINER_GIT_NAME="Your Name"
export DEVCONTAINER_GIT_EMAIL="you@example.com"
code .
```

Ensure VS Code receives the variables; an already-running instance may need
restarting. During container creation or rebuilding, each variable fills only its
corresponding missing global Git setting. Changing a variable does not overwrite
an identity already saved in the container; use `git config` to change that identity.

## Understand what persists

| Location | What it contains | Survives a container rebuild? |
| --- | --- | --- |
| Your project folder | Source files and results saved in the workspace | Yes; this is your host folder |
| `/home/vscode` | Conda environments, Git settings, and user tool data | Yes; stored in a container-specific named volume |
| `/usr/local/share/nvm` | nvm, built-in Node, and additional Node versions | Built-in versions are restored; versions installed manually need reinstalling |
| Other container locations | Files and tools added outside the workspace or home | Manual changes generally need recreating |

Keep work you want to retain in the project folder. Removing the named home volume
deletes its environments and settings. The home volume is intended for this
container setup; do not assume a different project will share it.

Run **Dev Containers: Rebuild Container** after changing system packages in the
Dockerfile or mounts in `devcontainer.json`. The retained home volume is reused,
and setup updates its Python environments.

## Use Codex or Claude

The template installs the Codex and Claude Code VS Code extensions. Sign in to the
tools you use from inside the container window. Accounts and host credentials are
not included or mounted by default.

To share existing host configuration instead, add only the mounts you need to the
`mounts` array in `.devcontainer/devcontainer.json`. Keep the home volume entry:

```json
[
  "source=${devcontainerId}-vscode-home,target=/home/vscode,type=volume",
  "source=${localEnv:HOME}/.codex/config.toml,target=/home/vscode/.codex/config.toml,type=bind,readonly",
  "source=${localEnv:HOME}/.codex/auth.json,target=/home/vscode/.codex/auth.json,type=bind",
  "source=${localEnv:HOME}/.claude,target=/home/vscode/.claude,type=bind"
]
```

Check that every host source exists before adding its mount, then rebuild. These
are optional examples, not required setup steps. The Codex auth-file example
assumes file-based authentication; the writable mount permits token refresh.
Paths referenced by shared configuration must also exist in the container. Other
Codex data remains in the container home unless you mount it separately.

Container commands can read shared credentials and change writable mounted files.
The `vscode` user also has passwordless sudo inside the container. Use the template
with repositories and tools you trust.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| The container will not start | Confirm the host container engine is running and inspect the build output. If you added credential mounts, check their source files exist. |
| Python cannot import an included package | Activate `python3.14`, or use the explicit `conda run` command above. Check the selected notebook kernel too. |
| A Python dependency update fails | Read the Conda error, check the YAML package names and compatibility, then rerun `post-create.sh`. |
| `nvm` is unavailable | Open a new Bash terminal after setup finishes. |
| Plotly cannot export an image | Run the verification script; it exercises Chromium and all three export formats. |
| A bind mount reports permission denied on Fedora | Inspect host SELinux denials and your container engine's mount-labeling options. Do not relabel your entire home directory or disable SELinux. |

## Configuration reference

| File | Purpose |
| --- | --- |
| `.devcontainer/Dockerfile` | System packages, user, Miniconda, nvm, and Node versions |
| `.devcontainer/devcontainer.json` | VS Code settings, extensions, mounts, and setup command |
| `.devcontainer/environments/python3.14.yaml` | Python environment dependencies |
| `.devcontainer/post-create.sh` | Git defaults, shell initialization, and environment creation/update |
| `.devcontainer/nvm-init.sh` | Loads nvm in interactive Bash shells |
| `.devcontainer/verify.sh` | Checks Node, npm, Chromium, nvm, and Python dependency consistency; runs `verify.py` |
| `.devcontainer/verify.py` | Checks Fedora packages, Python imports, data/document operations, chart exports, and Jupyter execution |
| `AGENTS.md` | Guidance for coding agents working on this template |
| `KNOWLEDGE.ttl` | Catalog of knowledge graph modules and their dependencies |
| `.knowledge/*.ttl` | Graph modules covering configuration, verification, guidance, and the bundled skill |

Run `bash .devcontainer/verify.sh` to perform both shell and Python checks. It
selects the Python 3.14 Conda environment automatically; you do not need to run
`verify.py` separately.

Setup creates or updates one environment per `.devcontainer/environments/*.yaml`
file with `conda env update --prune`, which also creates missing environments,
using the filename as the environment name. If you rename the default
environment, update its YAML name, the VS Code interpreter path, verification
commands, `AGENTS.md`, and the affected graph modules in `.knowledge/` together.

The Dockerfile pins nvm by version and Git commit. Update both `NVM_VERSION` and
`NVM_COMMIT` when changing nvm. nvm checks downloaded Node archive checksums.

Miniconda is downloaded from Anaconda over HTTPS using its `latest` installer URL,
without a pinned version or separate checksum verification. Fedora is pinned to
release 44, but its image is not pinned by digest; most Conda package versions
are also unpinned. Rebuilds may therefore resolve different package versions.
Run verification after rebuilding; it is a functional check, not a
vulnerability scan.

The container uses Fedora 44 independently of the host OS. Its user is `vscode`,
and Dev Containers adjusts the UID to match the host. Installers support x86_64
and aarch64; the complete configuration has been exercised on x86_64 only.

### System tools

Packages come from Fedora repositories with RPM signature checking enabled.
Optional weak dependencies are omitted and the package cache is cleaned.

| Purpose | Packages |
| --- | --- |
| Shell and downloads | `bash`, `bash-completion`, `ca-certificates`, `curl-minimal` |
| Source control and remote access | `git`, `gh`, `openssh-clients` |
| User setup | `sudo`, `shadow-utils` |
| Native builds and patches | `gcc`, `gcc-c++`, `make`, `cmake`, `pkgconf-pkg-config`, `patch`, `patchutils`, `diffutils` |
| Processes and filesystems | `findutils`, `procps-ng`, `hostname`, `which`, `util-linux` |
| Archives | `tar`, `gzip`, `bzip2`, `xz`, `zstd`, `unzip`, `zip` |
| Inspection, scripts, and transfers | `less`, `ripgrep`, `jq`, `file`, `ShellCheck`, `dos2unix`, `rsync` |
| Network diagnostics | `bind-utils`, `iproute` |
| Plotly exports | `chromium` |
| Locale | `glibc-langpack-en` |
