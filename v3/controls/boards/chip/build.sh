#!/bin/sh
# Builds the programs of all boards: sh build.sh OUTDIR [38400|115200]     needs arm-none-eabi-g++, or a zig compiler in ZIG
set -e; H=$(cd "$(dirname "$0")" && pwd); O=${1:-$H/out}; B=${2:-38400}; mkdir -p "$O"; F="-Os -std=c++11 -ffunction-sections -fdata-sections -fno-exceptions -fno-rtti -fno-threadsafe-statics -w -DLINE_BAUD=$B -I$H/.. -I$H/../../core -I$H/../../../zone-kit"
if [ -n "$ZIG" ]; then CC="$ZIG c++ -target thumb-freestanding-eabi -mcpu=cortex_m0plus -fno-sanitize=all -I$H/tiny"; L="-Wl,--gc-sections"; else CC="arm-none-eabi-g++ -mcpu=cortex-m0plus -mthumb"; L="-nostartfiles -Wl,--gc-sections --specs=nano.specs --specs=nosys.specs"; fi
for n in ${ONLY:-sb1 wb1 lt nbk os1}; do $CC $F -T "$H/chip.ld" $L "$H/start.cpp" "$H/$n.cpp" -o "$O/$n.elf" & done; wait; ls -l "$O"/*.elf
X=$(command -v arm-none-eabi-objcopy || command -v llvm-objcopy) && for n in ${ONLY:-sb1 wb1 lt nbk os1}; do "$X" -O ihex "$O/$n.elf" "$O/$n.hex"; done
