# Fedora base image.
FROM registry.fedoraproject.org/fedora:latest

# Install Fedora packages without optional dependencies.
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

# Create the vscode user and group.
RUN groupadd --gid 1000 vscode \
    && useradd --uid 1000 --gid vscode --create-home --shell /bin/bash vscode \
    # Allow vscode to run sudo without a password.
    && printf 'vscode ALL=(ALL) NOPASSWD:ALL\n' > /etc/sudoers.d/vscode \
    && chmod 0440 /etc/sudoers.d/vscode \
    # Create Codex and Claude configuration directories. Docker copies the image’s /home/vscode contents into an empty named volume by default.
    && install -d -o vscode -g vscode /home/vscode/.claude /home/vscode/.codex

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

# Keep nvm outside the persistent home.
ENV NVM_DIR=/usr/local/share/nvm

# Install the latest published nvm and Node releases.
RUN release="$(curl -fsSL --retry 3 https://api.github.com/repos/nvm-sh/nvm/releases/latest)" \
    && tag="$(printf '%s' "$release" | jq -er '.tag_name | select(type == "string" and length > 0)')" \
    && git clone --depth 1 --branch "$tag" \
        https://github.com/nvm-sh/nvm.git "$NVM_DIR" \
    # Keep a version-independent path for noninteractive shells.
    && bash -c '. "$NVM_DIR/nvm.sh" && nvm install node && nvm alias default "$(nvm current)" && ln -s "$NVM_BIN" "$NVM_DIR/default-bin"' \
    # Let vscode install additional Node versions.
    && chown -R vscode:vscode "$NVM_DIR"

# Add Node and npm to PATH for scripts.
ENV PATH=${NVM_DIR}/default-bin:$PATH
# Load nvm in login shells.
COPY nvm-init.sh /etc/profile.d/nvm.sh
# Load nvm from /etc/bashrc and check Node and npm.
RUN printf '\n. /etc/profile.d/nvm.sh\n' >> /etc/bashrc \
    && node --version \
    && npm --version
