# Working in this repository

This repository is a Fedora-based VS Code Dev Container template, not an application.

- Start in `.devcontainer/`. The Dockerfile defines system packages and runtimes, `devcontainer.json` defines mounts and VS Code settings, and `environments/dev.yaml` defines the Conda environment. `post-create.sh` applies the environment after container creation.
- Keep `README.md` aligned with user-facing configuration changes.
- Check edited shell scripts with `bash -n`. For changes to image build or setup, verify by rebuilding the container when Docker is available.
