#!/bin/sh
exec "$(dirname "$(readlink -f "$0")")/bin/tahoe-icons" uninstall "$@"
