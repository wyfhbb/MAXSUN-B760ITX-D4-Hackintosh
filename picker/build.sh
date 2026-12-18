#!/usr/bin/env bash
# Called by build-picker.py from the extracted AUDK root.
set -eo pipefail
export NIX_HARDENING_ENABLE=""
gcc --version
python3 --version
nasm -v
source ./edksetup.sh
export PATH="$PWD/BaseTools/ImageTool:$PATH"
make -C BaseTools/ImageTool -j"${JOBS:-4}" CC=gcc
build -a X64 -t GCC -b RELEASE -p OpenCorePkg/OpenCorePkg.dsc \
    -m OpenCorePkg/Platform/OpenCanopy/OpenCanopy.inf -n "${JOBS:-4}"
