# Working in this repository

This repository is a Fedora-based VS Code Dev Container template, not an application.

- Start in `.devcontainer/`. The Dockerfile installs system packages and Miniconda. `devcontainer.json` defines mounts and VS Code settings. `environments/dev.yaml` defines the default Conda environment, and `post-create.sh` sets up Conda environments, Git identity, and Node.js.
- Keep `README.md` aligned with user-facing configuration changes.
- Check edited shell scripts with `bash -n`. For changes to image build or setup, verify by rebuilding the container when Docker is available.
