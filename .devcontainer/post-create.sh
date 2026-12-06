#!/usr/bin/env bash

## Script setup

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

## Conda environments

conda init bash

# Skip environment setup when there are no YAML definitions.
shopt -s nullglob
environment_files=(.devcontainer/environments/*.yaml)

# Create or update the environments named in the YAML on the home volume.
for file in "${environment_files[@]}"; do
    env -u CONDA_DEFAULT_ENV CONDA_ENVS_PATH="$HOME/.conda/envs" \
        conda env update --file "$file"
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

(
    # nvm's shell functions require nounset to be off.
    set +u
    # shellcheck source=/dev/null
    . "$NVM_DIR/nvm.sh" --no-use
    if ! node_bin="$(nvm which default 2>/dev/null)"; then
        nvm install node
        nvm alias default "$(nvm current)"
        node_bin="$(nvm which default)"
    fi
    # Use the same Node default in non-interactive shells.
    ln -sfnT "$(dirname "$node_bin")" "$NVM_DIR/default-bin"
)

## nvm shell initialization

# shellcheck disable=SC2016
nvm_init='[ -s "$HOME/.nvm/nvm.sh" ] && . "$HOME/.nvm/nvm.sh"'
if [[ ! -e "$HOME/.bashrc" ]] || ! rg --fixed-strings --line-regexp --quiet -- "$nvm_init" "$HOME/.bashrc"; then
    printf '\n%s\n' "$nvm_init" >> "$HOME/.bashrc"
fi
