# shellcheck shell=bash
# nvm is a shell function; load it for interactive Bash sessions.
if [ -n "${BASH_VERSION:-}" ]; then
    case "$-" in
        *i*)
            if [ -s "$NVM_DIR/nvm.sh" ]; then
                # shellcheck source=/dev/null
                . "$NVM_DIR/nvm.sh"
            fi
            ;;
    esac
fi
