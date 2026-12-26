export PATH := env_var('HOME') + "/.blood/bin:" + env_var('PATH')

default: ci

# Install the pinned compiler
setup:
    curl -fsSLo /tmp/blood-install.sh https://raw.githubusercontent.com/anomalyco/blood/v0.0.23/tools/install/install.sh
    sh /tmp/blood-install.sh --version 0.0.23

# Fetch the locked test dependency
fetch:
    blood pkg fetch

check:
    blood check

test *args:
    blood test {{args}}

# The property and seeded tests on input that nobody has tried yet
deep times="30":
    tools/deep.py {{times}}

# Memory errors, then data races; needs clang's runtime (libclang-rt-18-dev on Ubuntu)
sanitize:
    blood test --asan --skip-tag vm
    blood test --tsan --skip-tag vm

ci: fetch check test docs

# Check the tutorial's code and output against the real programs, and the links
docs:
    python3 docs/check.py

# Run every schedule test under more interleavings
seeds count="200":
    blood test --tag vm --seeds 0:{{count}}

# The supervised device connection from the README
example:
    blood run leikari_examples.device.main

# A link that notices when its device falls silent, and connects anew
connection:
    blood run leikari_examples.connection.main

# Thousands of actors push sand around: `just sandpile [SIDE] [lossy]`
sandpile *args:
    blood run --release leikari_examples.sandpile.main -- {{args}}

# One thread per actor against the pool (about half a minute)
bench:
    blood run --release leikari_examples.bench.main

# What 10, 1,000 and 100,000 keyed timers cost, and how late they are (about 15 seconds)
timer-bench:
    blood run --release leikari_examples.timer_bench.main
