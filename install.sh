#!/bin/sh
exec ruby "$(dirname "$0")/scripts/skills.rb" install "$@"
