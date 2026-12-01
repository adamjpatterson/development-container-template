# # Working in this repository
#
# This repository configures a Fedora development container; it has no application
# build. Keep the Dockerfile package inventory and setup instructions in README.md
# consistent with configuration changes.
#
# ## Python
#
# Use `conda run --no-capture-output -n python3.14 python ...` for Python commands.
# The default command-line Python may belong to Conda's base environment. VS Code's
# configured interpreter is `/home/vscode/.conda/envs/python3.14/bin/python`.
# Manage shared dependencies in `.devcontainer/environments/python3.14.yaml`.
#
# ## Validation
#
# Run from the repository root:
#
# ```bash
# shellcheck .devcontainer/*.sh
# for script in .devcontainer/*.sh; do bash -n "$script" || exit 1; done
# git diff --check
# bash .devcontainer/verify.sh
# ```
#
# The verification script checks installed packages, shell initialization, Python
# dependencies, Jupyter kernel execution, and chart exports. It creates temporary
# files and removes them afterward. It needs a configured container and does not
# install packages or access credentials. A full image rebuild requires a container
# engine on the host.
#
# ## Container conventions
#
# - `post-create.sh` updates every environment YAML and resolves paths from its location.
# - Preserve the persistent home and existing user settings.
# - Keep nvm outside the persistent home; its startup hook must also work with an
#   existing `.bashrc` that does not source `/etc/bashrc`.
# - Do not print mounted authentication files or include credentials in checks.
# - Authentication mounts are opt-in; keep the default configuration usable without
#   host Codex or Claude files.

# Repository knowledge graph (Turtle). Sources are relative file IRIs.
@prefix kg: <urn:devcontainer:> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

kg:Concept a rdfs:Class ; rdfs:comment "A configuration concept, capability, or lifecycle step grounded in repository sources." .
kg:Source a rdfs:Class ; rdfs:subClassOf kg:Concept ; rdfs:comment "A repository file supporting graph claims; follow its relative IRI for full contents." .
kg:contains a rdf:Property ; rdfs:comment "Groups a source or concept within a larger configuration." .
kg:source a rdf:Property ; rdfs:range kg:Source ; rdfs:comment "Links a concept to a file that supports its description." .
kg:uses a rdf:Property ; rdfs:comment "Depends on or consumes another concept during operation." .
kg:configures a rdf:Property ; rdfs:comment "Sets up the target concept." .
kg:invokes a rdf:Property ; rdfs:comment "Runs a lifecycle step or verification program." .
kg:enables a rdf:Property ; rdfs:comment "Provides the target capability." .
kg:checks a rdf:Property ; rdfs:comment "Verifies aspects of the target configuration or capability." .
kg:preserves a rdf:Property ; rdfs:comment "Retains existing state or settings while configuring the container." .

kg:repository a kg:Concept ; rdfs:label "Fedora development container template" ;
    rdfs:comment "Development environment configuration with no application build. Scope is .devcontainer; .agents is excluded. Existing repository guidance is preserved above as Turtle comments." ;
    kg:contains <.devcontainer/Dockerfile>, <.devcontainer/devcontainer.json>,
        <.devcontainer/post-create.sh>, <.devcontainer/nvm-init.sh>,
        <.devcontainer/environments/python3.14.yaml>, <.devcontainer/verify.sh>,
        <.devcontainer/verify.py> ;
    kg:enables kg:development ; kg:contains kg:validation .

<.devcontainer/Dockerfile> a kg:Source ; rdfs:label "Image build" ;
    kg:configures kg:fedora, kg:systemPackages, kg:user, kg:conda, kg:nvm, kg:node, kg:shell .
<.devcontainer/devcontainer.json> a kg:Source ; rdfs:label "Dev Container configuration" ;
    kg:uses <.devcontainer/Dockerfile> ;
    kg:configures kg:home, kg:user, kg:editor, kg:gitIdentity ;
    kg:invokes kg:postCreate .
<.devcontainer/post-create.sh> a kg:Source ; rdfs:label "Post-create setup script" ; kg:configures kg:postCreate .
<.devcontainer/nvm-init.sh> a kg:Source ; rdfs:label "Interactive Bash nvm hook" ; kg:configures kg:shell .
<.devcontainer/environments/python3.14.yaml> a kg:Source ; rdfs:label "Shared Python environment specification" ; kg:configures kg:python .
<.devcontainer/verify.sh> a kg:Source ; rdfs:label "Verification entry point" ; kg:invokes <.devcontainer/verify.py> ; kg:configures kg:verification .
<.devcontainer/verify.py> a kg:Source ; rdfs:label "Python smoke checks" ; kg:checks kg:python, kg:systemPackages, kg:editor, kg:data, kg:documents, kg:charts, kg:jupyter .

kg:development a kg:Concept ; rdfs:label "Development capabilities" ;
    kg:uses kg:fedora, kg:systemPackages, kg:node, kg:python, kg:editor .
kg:fedora a kg:Concept ; rdfs:label "Fedora 44 base image" ;
    rdfs:comment "Uses registry.fedoraproject.org/fedora:44 and en_US.UTF-8 locale." ; kg:source <.devcontainer/Dockerfile> .
kg:systemPackages a kg:Concept ; rdfs:label "Signed Fedora system packages" ;
    rdfs:comment "DNF enables GPG checking and omits weak dependencies. Inventory covers Bash, Git/GitHub CLI, SSH, build tools, archives, ripgrep, jq, ShellCheck, networking tools, and Chromium. Full inventory is maintained in Dockerfile; verification extracts its DNF package list, ignoring full-line comments, and checks RPM providers." ;
    kg:enables kg:charts ; kg:source <.devcontainer/Dockerfile>, <.devcontainer/verify.py> .
kg:user a kg:Concept ; rdfs:label "vscode container user" ;
    rdfs:comment "Image creates UID/GID 1000 with Bash and passwordless sudo; Dev Containers updates the remote user UID. Empty .claude and .codex directories are created; no authentication files are mounted by default." ;
    kg:uses kg:home ; kg:source <.devcontainer/Dockerfile>, <.devcontainer/devcontainer.json> .
kg:home a kg:Concept ; rdfs:label "Persistent home volume" ;
    rdfs:comment "A volume named from devcontainerId persists /home/vscode, including user settings and Conda environments." ;
    kg:contains kg:python, kg:gitIdentity ; kg:source <.devcontainer/devcontainer.json> .
kg:conda a kg:Concept ; rdfs:label "Miniconda installation" ;
    rdfs:comment "Installed under /opt/conda for x86_64 or aarch64, outside the persistent home. Dockerfile writes /opt/conda/.condarc with conda-forge and strict channel priority. Conda is on PATH." ;
    kg:configures kg:python ; kg:source <.devcontainer/Dockerfile> .
kg:nvm a kg:Concept ; rdfs:label "Pinned nvm installation" ;
    rdfs:comment "nvm v0.41.0 is checked against commit 4e8758a801eea9479b32a904f31093e410ddaba4. NVM_DIR is /usr/local/share/nvm, outside persistent home and writable by vscode." ;
    kg:configures kg:node ; kg:source <.devcontainer/Dockerfile> .
kg:node a kg:Concept ; rdfs:label "Node.js and npm" ;
    rdfs:comment "Build default is Node 26.13.1; versioned bin directory on PATH supports scripts without sourcing nvm. Interactive shells can switch versions." ;
    kg:uses kg:nvm ; kg:source <.devcontainer/Dockerfile> .
kg:shell a kg:Concept ; rdfs:label "Interactive Bash initialization" ;
    rdfs:comment "The nvm hook loads nvm.sh only for interactive Bash when present. Dockerfile installs it at /etc/profile.d/nvm.sh and sources it from /etc/bashrc; post-create adds an exact-line guarded hook to existing .bashrc files, including ones that omit /etc/bashrc. Conda initializes Bash separately." ;
    kg:uses kg:nvm, kg:conda ; kg:source <.devcontainer/nvm-init.sh>, <.devcontainer/Dockerfile>, <.devcontainer/post-create.sh> .
kg:postCreate a kg:Concept ; rdfs:label "Idempotent environment setup" ;
    rdfs:comment "Resolves repository root from script location. Groups Conda setup first: requires environment YAML files, initializes Bash, then runs conda env update --prune for every environments/*.yaml at $HOME/.conda/envs/<filename stem>, creating missing environments. Git identity defaults and the guarded .bashrc nvm hook follow, preserving existing settings." ;
    kg:uses kg:conda, <.devcontainer/environments/python3.14.yaml> ;
    kg:configures kg:python, kg:shell, kg:gitIdentity ; kg:preserves kg:home, kg:gitIdentity ;
    kg:source <.devcontainer/post-create.sh> .
kg:gitIdentity a kg:Concept ; rdfs:label "Optional Git identity defaults" ;
    rdfs:comment "DEVCONTAINER_GIT_NAME and DEVCONTAINER_GIT_EMAIL pass host environment values to setup; each global setting is written only if the supplied value is nonempty and the setting is absent." ;
    kg:source <.devcontainer/devcontainer.json>, <.devcontainer/post-create.sh> .
kg:python a kg:Concept ; rdfs:label "Shared Python 3.14 environment" ;
    rdfs:comment "Environment python3.14 uses conda-forge and nodefaults. Shared dependencies belong in its YAML; invoke Python through conda run --no-capture-output -n python3.14 python." ;
    kg:enables kg:jupyter, kg:data, kg:documents, kg:charts, kg:quality ;
    kg:source <.devcontainer/environments/python3.14.yaml>, <.devcontainer/post-create.sh> .
kg:editor a kg:Concept ; rdfs:label "VS Code tooling and interpreter" ;
    rdfs:comment "Interpreter is /home/vscode/.conda/envs/python3.14/bin/python. Extensions provide Python, Pylance, Jupyter, Black, Prettier, Claude Code and OpenAI ChatGPT. Prettier formats JSON/JSONC; Black formats Python/notebooks." ;
    kg:uses kg:python, kg:jupyter ; kg:source <.devcontainer/devcontainer.json> .
kg:jupyter a kg:Concept ; rdfs:label "Notebooks and widgets" ;
    rdfs:comment "Jupyter, ipykernel, ipywidgets and tqdm support interactive work. Verification starts a kernel, executes Python 3.14 and widget imports, and checks widget creation; visual notebook widget behavior needs manual checking." ;
    kg:source <.devcontainer/environments/python3.14.yaml>, <.devcontainer/verify.py> .
kg:data a kg:Concept ; rdfs:label "Data analysis and storage" ;
    rdfs:comment "NumPy, SciPy, scikit-learn, statsmodels and pandas support analysis; openpyxl, xlrd and PyArrow support spreadsheet/columnar data. DuckDB and SQLAlchemy support SQL; requests, BeautifulSoup and lxml support HTTP/HTML. Smoke checks round-trip Excel/Parquet and aggregate a DataFrame in DuckDB." ;
    kg:source <.devcontainer/environments/python3.14.yaml>, <.devcontainer/verify.py> .
kg:documents a kg:Concept ; rdfs:label "Documents, images and configuration" ;
    rdfs:comment "Pillow, pypdf, python-docx and PyYAML support images, PDFs, Word documents and YAML. Verification round-trips a Word paragraph and verifies an exported PNG." ;
    kg:source <.devcontainer/environments/python3.14.yaml>, <.devcontainer/verify.py> .
kg:charts a kg:Concept ; rdfs:label "Chart generation and export" ;
    rdfs:comment "Matplotlib, Plotly, Altair and Seaborn provide plotting; python-kaleido and vl-convert-python support static rendering. Chromium is installed for browser-backed exports. Verification renders Matplotlib PNG and Plotly PNG/SVG/PDF, checking sizes and PNG integrity." ;
    kg:source <.devcontainer/environments/python3.14.yaml>, <.devcontainer/Dockerfile>, <.devcontainer/verify.py> .
kg:quality a kg:Concept ; rdfs:label "Python formatting, testing and packaging tools" ;
    rdfs:comment "Environment includes pip, Black, Ruff, pytest, pytest-cov and python-build. Verification imports declared packages using explicit package-to-module mappings and runs Ruff's version command." ;
    kg:source <.devcontainer/environments/python3.14.yaml>, <.devcontainer/verify.py> .
kg:validation a kg:Concept ; rdfs:label "Repository validation workflow" ;
    rdfs:comment "From repository root run ShellCheck, bash -n for each shell script, git diff --check, then bash .devcontainer/verify.sh. A full image rebuild requires a host container engine." ;
    kg:invokes kg:verification .
kg:verification a kg:Concept ; rdfs:label "Configured-container smoke verification" ;
    rdfs:comment "Checks Node, npm, Chromium, interactive nvm version/current/writeability, pip dependency consistency, Python version and editor interpreter match, installed RPM inventory, Python imports, data/document/chart operations and Jupyter execution. Uses temporary outputs and cleanup; needs the configured container and installs no packages or credentials." ;
    kg:checks kg:node, kg:nvm, kg:shell, kg:python, kg:systemPackages, kg:editor, kg:data, kg:documents, kg:charts, kg:jupyter, kg:quality ;
    kg:source <.devcontainer/verify.sh>, <.devcontainer/verify.py> .
