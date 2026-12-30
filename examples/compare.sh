#!/bin/sh
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

# Builds the two releases of the example on the home page, and compares them. What it
# prints belongs into compare.txt. The argument is the published crossbin to run, which
# needs GCC and glibc 2.34 or newer.
set -eu
crossbin=$(realpath "$1")
cd "$(mktemp -d)"
mkdir old new build

# Only what the program calls decides which glibc it needs. fcntl64 came with 2.28.
cat > old.c <<'C'
extern int fcntl64(int, int, ...);
void _start(void) { fcntl64(0, 1); for (;;) {} }
C
# Everything that is linked normally with glibc 2.34 or newer needs 2.34.
cat > new.c <<'C'
int main(void) { return 0; }
C
gcc -nostartfiles -o build/mytool old.c
tar -czf old/mytool-linux-x64.tar.gz -C build mytool
gcc -o build/mytool new.c
tar -czf new/mytool-linux-x64.tar.gz -C build mytool

echo '$ crossbin compare old new'
"$crossbin" compare old new || true
