#!/bin/sh
# Prevent network lookups during private standalone validation.
if [ "$1" = "--version" ]; then
 exec /home/siheon/.local/share/module-knowledge/tools/tectonic-0.17.0/tectonic --version
fi
exec /home/siheon/.local/share/module-knowledge/tools/tectonic-0.17.0/tectonic --only-cached "$@"
