#!/usr/bin/env bash

## Script setup

# Fail on errors, unset variables, and failed pipelines.
set -euo pipefail

# Change to the repository root using this script's location.
cd "$(dirname "${BASH_SOURCE[0]}")/.."

## Conda environments

# Leave the YAML list empty when no files match.
shopt -s nullglob
# Collect Conda environment YAML files.
environment_files=(.devcontainer/environments/*.yaml)

# Initialize Conda for new Bash terminals; safe to rerun.
conda init bash

# Store Conda environments in the persistent home volume.
for file in "${environment_files[@]}"; do
    # Use the YAML filename as the environment name.
    env_prefix="$HOME/.conda/envs/$(basename "$file" .yaml)"
    # Create or update the Conda environment without pruning extra packages.
    conda env update --prefix "$env_prefix" --file "$file"
done

## Git identity

# Set missing Git name and email from optional host variables.
if [[ -n "${DEVCONTAINER_GIT_NAME:-}" ]] && ! git config --global --get user.name >/dev/null; then
    git config --global user.name "$DEVCONTAINER_GIT_NAME"
fi
if [[ -n "${DEVCONTAINER_GIT_EMAIL:-}" ]] && ! git config --global --get user.email >/dev/null; then
    git config --global user.email "$DEVCONTAINER_GIT_EMAIL"
fi

## nvm shell initialization

# Give the user write access after Dev Containers sets their UID and GID.
sudo chown -hR "$(id -u):$(id -g)" "${NVM_DIR:?NVM_DIR must be set}"

# Existing .bashrc files may skip /etc/bashrc.
touch "$HOME/.bashrc"
# Add the nvm startup command to .bashrc once.
if ! rg --fixed-strings --line-regexp --quiet '. /etc/profile.d/nvm.sh' "$HOME/.bashrc"; then
    printf '\n. /etc/profile.d/nvm.sh\n' >> "$HOME/.bashrc"
fi
