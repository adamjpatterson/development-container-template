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

## Node.js and nvm

export NVM_DIR="$HOME/.nvm"
if [[ ! -s "$NVM_DIR/nvm.sh" ]]; then
    curl -fsSL --retry 3 https://raw.githubusercontent.com/nvm-sh/nvm/v0.41.0/install.sh |
        PROFILE=/dev/null bash
fi

# nvm's shell functions do not run under nounset.
(
    set +u
    # shellcheck source=/dev/null
    . "$NVM_DIR/nvm.sh" --no-use
    if ! node_bin="$(nvm which default 2>/dev/null)"; then
        nvm install node
        nvm alias default "$(nvm current)"
        node_bin="$(nvm which default)"
    fi
    ln -sfnT "$(dirname "$node_bin")" "$NVM_DIR/default-bin"
)

# Replace the loader used by earlier versions of this template.
touch "$HOME/.bashrc"
sed -i '\|^\. /etc/profile\.d/nvm\.sh$|d' "$HOME/.bashrc"
# shellcheck disable=SC2016
nvm_init='[ -s "$HOME/.nvm/nvm.sh" ] && . "$HOME/.nvm/nvm.sh"'
if ! rg --fixed-strings --line-regexp --quiet -- "$nvm_init" "$HOME/.bashrc"; then
    printf '\n%s\n' "$nvm_init" >> "$HOME/.bashrc"
fi
