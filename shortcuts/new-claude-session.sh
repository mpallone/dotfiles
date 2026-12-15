#!/bin/sh
set -eu

# Resolve the installed symlink before looking for the shared launcher.
script=$(realpath "$0")
exec "$(dirname "$script")/new-agent-session.sh" claude
