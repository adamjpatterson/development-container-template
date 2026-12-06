## Fedora base image
FROM registry.fedoraproject.org/fedora:latest

## System packages and locale
RUN dnf install -y --setopt=gpgcheck=1 \
        bash bash-completion ca-certificates curl-minimal \
        git gh openssh-clients sudo shadow-utils \
        # Compile C and C++ extensions.
        gcc gcc-c++ make cmake pkgconf-pkg-config patch patchutils diffutils \
        findutils procps-ng hostname which util-linux \
        tar gzip bzip2 xz zstd unzip zip less glibc-langpack-en \
        ripgrep jq file ShellCheck dos2unix rsync \
        bind-utils iproute \
        # Export Plotly charts with Chromium.
        chromium \
    # Remove DNF's package cache.
    && dnf clean all \
    && rm -rf /var/cache/dnf

# Use the installed UTF-8 locale.
ENV LANG=en_US.UTF-8

## Container user and home directory
RUN groupadd --gid 1000 vscode \
    && useradd --uid 1000 --gid vscode --create-home --shell /bin/bash vscode \
    # Allow vscode to run sudo without a password.
    && printf 'vscode ALL=(ALL) NOPASSWD:ALL\n' > /etc/sudoers.d/vscode \
    && chmod 0440 /etc/sudoers.d/vscode \
    # Create Codex and Claude configuration directories. Docker copies the image’s /home/vscode contents into an empty named volume by default.
    && install -d -o vscode -g vscode /home/vscode/.claude /home/vscode/.codex

## Python and Conda

# Install Miniconda for the container architecture.
RUN case "$(uname -m)" in x86_64|aarch64) ;; *) exit 1 ;; esac \
    && curl -fsSL --retry 3 \
        "https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-$(uname -m).sh" \
        -o /tmp/miniconda.sh \
    # Keep Conda outside the persistent home.
    && bash /tmp/miniconda.sh -b -p /opt/conda \
    && rm /tmp/miniconda.sh \
    # Prefer conda-forge with strict priority.
    && printf 'channels:\n  - conda-forge\nchannel_priority: strict\n' > /opt/conda/.condarc

# Add Conda to PATH for scripts.
ENV PATH=/opt/conda/bin:$PATH

## Node.js and npm PATH

# post-create.sh installs Node and sets this link in the home volume.
ENV PATH=/home/vscode/.nvm/default-bin:$PATH
