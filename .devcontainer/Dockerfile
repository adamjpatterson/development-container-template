# Fedora base image.
FROM registry.fedoraproject.org/fedora:44

# Install Fedora packages without optional dependencies.
RUN dnf install -y --setopt=gpgcheck=1 --setopt=install_weak_deps=False \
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
    # Create Codex and Claude configuration directories.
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

# Update the nvm tag and commit together.
ARG NVM_VERSION=v0.41.0
ARG NVM_COMMIT=4e8758a801eea9479b32a904f31093e410ddaba4
# Built-in Node version.
ARG NODE_VERSION=26.13.1
# Keep nvm outside the persistent home.
ENV NVM_DIR=/usr/local/share/nvm

# Install nvm and Node.
RUN git clone --depth 1 --branch "$NVM_VERSION" \
        https://github.com/nvm-sh/nvm.git "$NVM_DIR" \
    # Check the nvm commit matches NVM_COMMIT.
    && test "$(git -C "$NVM_DIR" rev-parse HEAD)" = "$NVM_COMMIT" \
    # Run nvm's shell function in Bash.
    && bash -c '. "$NVM_DIR/nvm.sh" && nvm install "$1" && nvm alias default "$1"' \
        -- "$NODE_VERSION" \
    # Let vscode install additional Node versions.
    && chown -R vscode:vscode "$NVM_DIR"

# Add Node and npm to PATH for scripts.
ENV PATH=${NVM_DIR}/versions/node/v${NODE_VERSION}/bin:$PATH
# Load nvm in login shells.
COPY nvm-init.sh /etc/profile.d/nvm.sh
# Load nvm from /etc/bashrc and check Node and npm.
RUN printf '\n. /etc/profile.d/nvm.sh\n' >> /etc/bashrc \
    && node --version \
    && npm --version
