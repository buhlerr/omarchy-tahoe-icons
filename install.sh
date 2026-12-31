#!/bin/sh
# Manual install from a local clone. See --help. The native way is `omarchy icons install <url>`.
exec "$(dirname "$(readlink -f "$0")")/bin/tahoe-icons" install "$@"
