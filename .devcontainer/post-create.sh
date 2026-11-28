#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

shopt -s nullglob
environment_files=(.devcontainer/environments/*.yaml)
if (( ${#environment_files[@]} == 0 )); then
    printf 'No Conda environment YAML files found in .devcontainer/environments/.\n' >&2
    exit 1
fi

if [[ -n "${DEVCONTAINER_GIT_NAME:-}" ]] && ! git config --global --get user.name >/dev/null; then
    git config --global user.name "$DEVCONTAINER_GIT_NAME"
fi
if [[ -n "${DEVCONTAINER_GIT_EMAIL:-}" ]] && ! git config --global --get user.email >/dev/null; then
    git config --global user.email "$DEVCONTAINER_GIT_EMAIL"
fi

conda init bash

# Existing home volumes may have a .bashrc that does not source /etc/bashrc.
touch "$HOME/.bashrc"
if ! rg --fixed-strings --line-regexp --quiet '. /etc/profile.d/nvm.sh' "$HOME/.bashrc"; then
    printf '\n. /etc/profile.d/nvm.sh\n' >> "$HOME/.bashrc"
fi

for file in "${environment_files[@]}"; do
    env_prefix="$HOME/.conda/envs/$(basename "$file" .yaml)"
    if [[ -d "$env_prefix/conda-meta" ]]; then
        conda env update --prefix "$env_prefix" --file "$file" --prune
    else
        conda env create --prefix "$env_prefix" --file "$file"
    fi
done
