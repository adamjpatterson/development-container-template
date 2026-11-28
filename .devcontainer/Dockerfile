FROM registry.fedoraproject.org/fedora:44

# Use Fedora's signed packages and omit optional weak dependencies.
RUN dnf install -y --setopt=gpgcheck=1 --setopt=install_weak_deps=False \
        bash bash-completion ca-certificates curl-minimal \
        git gh openssh-clients sudo shadow-utils \
        gcc gcc-c++ make cmake pkgconf-pkg-config patch patchutils diffutils \
        findutils procps-ng hostname which util-linux \
        tar gzip bzip2 xz zstd unzip zip less glibc-langpack-en \
        ripgrep jq file ShellCheck dos2unix rsync \
        bind-utils iproute chromium \
    && dnf clean all \
    && rm -rf /var/cache/dnf

ENV LANG=en_US.UTF-8

RUN groupadd --gid 1000 vscode \
    && useradd --uid 1000 --gid vscode --create-home --shell /bin/bash vscode \
    && printf 'vscode ALL=(ALL) NOPASSWD:ALL\n' > /etc/sudoers.d/vscode \
    && chmod 0440 /etc/sudoers.d/vscode \
    && mkdir -p /home/vscode/.claude /home/vscode/.codex \
    && chown -R vscode:vscode /home/vscode/.claude /home/vscode/.codex

# Install and configure Conda in a reusable build layer.
RUN case "$(uname -m)" in x86_64|aarch64) ;; *) exit 1 ;; esac \
    && curl -fsSL --retry 3 \
        "https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-$(uname -m).sh" \
        -o /tmp/miniconda.sh \
    && bash /tmp/miniconda.sh -b -p /opt/conda \
    && rm /tmp/miniconda.sh \
    && /opt/conda/bin/conda config \
        --file /opt/conda/.condarc --add channels conda-forge \
    && /opt/conda/bin/conda config \
        --file /opt/conda/.condarc --remove channels defaults \
    && /opt/conda/bin/conda config \
        --file /opt/conda/.condarc --set channel_priority strict

ENV PATH=/opt/conda/bin:$PATH

# Keep nvm outside the persistent home volume, with an immutable source revision.
ARG NVM_VERSION=v0.41.0
ARG NVM_COMMIT=4e8758a801eea9479b32a904f31093e410ddaba4
ARG NODE_VERSION=26.13.1
ENV NVM_DIR=/usr/local/share/nvm

RUN git clone --depth 1 --branch "$NVM_VERSION" \
        https://github.com/nvm-sh/nvm.git "$NVM_DIR" \
    && test "$(git -C "$NVM_DIR" rev-parse HEAD)" = "$NVM_COMMIT" \
    && bash -c '. "$NVM_DIR/nvm.sh" && nvm install "$1" && nvm alias default "$1"' \
        -- "$NODE_VERSION" \
    && chown -R vscode:vscode "$NVM_DIR"

# Scripts can run Node without sourcing nvm; interactive shells can switch versions.
ENV PATH=${NVM_DIR}/versions/node/v${NODE_VERSION}/bin:$PATH
COPY nvm-init.sh /etc/profile.d/nvm.sh
RUN printf '\n. /etc/profile.d/nvm.sh\n' >> /etc/bashrc \
    && node --version \
    && npm --version
