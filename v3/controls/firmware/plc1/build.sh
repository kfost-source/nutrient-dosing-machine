#!/bin/sh
# Builds the program of PLC-1: sh build.sh OUTDIR [38400|115200]     Writes plc1.elf and plc1.uf2. Needs Python and arm-none-eabi-g++, or a zig compiler in ZIG
set -e; H=$(cd "$(dirname "$0")" && pwd); O=${1:-$H/out}; B=${2:-38400}; mkdir -p "$O"; F="-Os -std=c++11 -ffunction-sections -fdata-sections -fno-exceptions -fno-rtti -fno-threadsafe-statics -w -DLINE_BAUD=$B -I$H -I$H/.. -I$H/../../core -I$H/../../boards -I$H/../../../zone-kit"
if [ -n "$ZIG" ]; then CC="$ZIG c++ -target thumb-freestanding-eabihf -mcpu=cortex_m33 -fno-sanitize=all -I$H/tiny"; L="-Wl,--gc-sections -Wl,-e,Reset_Handler"; else CC="arm-none-eabi-g++ -mcpu=cortex-m33 -mthumb -mfloat-abi=hard -mfpu=fpv5-sp-d16"; L="-nostartfiles -Wl,--gc-sections --specs=nano.specs --specs=nosys.specs"; fi
$CC $F -T "$H/plc1.ld" $L "$H/start.cpp" "$H/plc1.cpp" -Wl,-s -o "$O/plc1.elf"; python3 "$H/uf2.py" "$O/plc1.elf" "$O/plc1.uf2"
