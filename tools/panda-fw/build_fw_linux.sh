#!/usr/bin/env bash
# Linux version of build_fw.sh: build panda_h7 firmware the way the pinned panda SConscript does (DEBUG build), from a
# git revision of the sunnypilot tree.  usage: build_fw_linux.sh <sunnypilot checkout> <rev> <name>
# Needs the Arm GNU Toolchain 13.2.Rel1 (x86_64-arm-none-eabi) unpacked in $PANDA_FW_DIR/gcc/, python with pycryptodome.
# Output: $PANDA_FW_DIR/out/<name>/{main.bin,panda_h7.bin.signed,main.elf}
# Check a new base first: building its unchanged revision must reproduce the shipped files byte for byte.
set -euo pipefail
SP="$1"; REV="$2"; NAME="$3"
T="${PANDA_FW_DIR:?set PANDA_FW_DIR to a folder holding the unpacked toolchain in gcc/}"
GCC="$T/gcc/arm-gnu-toolchain-13.2.Rel1-x86_64-arm-none-eabi/bin"
B="$T/b/$NAME"; OUT="$T/out/$NAME"
rm -rf "$B" "$OUT"; mkdir -p "$B" "$OUT"
git -C "$SP" archive "$REV" panda/board opendbc_repo/opendbc/safety | tar xf - -C "$B"
cd "$B/panda"
INC_OPENDBC="$B/opendbc_repo"
hash4() { python3 -c "import sys,hashlib;print('0x%08XU' % int.from_bytes(hashlib.sha256(open(sys.argv[1],'rb').read().replace(b'\r',b'')).digest()[:4],'little'))" "$1"; }
HH=$(hash4 board/health.h); CH=$(hash4 "$INC_OPENDBC/opendbc/safety/can.h")
mkdir -p o
if [ -f board/stm32h7/self_test.s ]; then
  # panda pinned by sunnypilot on openpilot 1.0 (bb6cef0): GITVERSION as a define (the prebuilt reads DEV-unknown-DEBUG),
  # -fdata-sections, the self test linked between startup and main, and compiled from the tree's top folder with
  # relative paths (the firmware embeds them as panda/board/... and opendbc_repo/...)
  cd "$B"
  P=panda/board
  FLAGS="-mcpu=cortex-m7 -mhard-float -DSTM32H7 -DSTM32H725xx -I$P/stm32h7/inc -mfpu=fpv5-d16 -DALLOW_DEBUG -DGITVERSION=\"DEV-unknown-DEBUG\" -DHEALTH_PACKET_VERSION=$HH -DCAN_PACKET_VERSION_HASH=$CH -Wall -Wextra -Wstrict-prototypes -Werror -mlittle-endian -mthumb -nostdlib -fno-builtin -std=gnu11 -fmax-errors=1 -T$P/stm32h7/stm32h7x5_flash.ld -fsingle-precision-constant -fdata-sections -Os -g"
  mkdir -p o
  "$GCC/arm-none-eabi-gcc" $FLAGS -o o/startup.o -c $P/stm32h7/startup_stm32h7x5xx.s
  "$GCC/arm-none-eabi-gcc" $FLAGS -o o/self_test.o -c $P/stm32h7/self_test.s
  "$GCC/arm-none-eabi-gcc" -o o/main.o -c $FLAGS -Ipanda -I$P/stm32h7/inc -Iopendbc_repo $P/main.c
  "$GCC/arm-none-eabi-gcc" -o "$OUT/main.elf" -Wl,--section-start,.isr_vector=0x8020000 $FLAGS o/startup.o o/self_test.o o/main.o
  cd "$B/panda"
else
  FLAGS="-mcpu=cortex-m7 -mhard-float -DSTM32H7 -DSTM32H725xx -Iboard/stm32h7/inc -mfpu=fpv5-d16 -DALLOW_DEBUG -DHEALTH_PACKET_VERSION=$HH -DCAN_PACKET_VERSION_HASH=$CH -Wall -Wextra -Wstrict-prototypes -Werror -mlittle-endian -mthumb -nostdlib -fno-builtin -std=gnu11 -fmax-errors=1 -Tboard/stm32h7/stm32h7x5_flash.ld -fsingle-precision-constant -Os -g"
  "$GCC/arm-none-eabi-gcc" $FLAGS -o o/startup.o -c board/stm32h7/startup_stm32h7x5xx.s
  "$GCC/arm-none-eabi-gcc" -o o/main.o -c $FLAGS -I. -Iboard/stm32h7/inc "-I$INC_OPENDBC" board/main.c
  "$GCC/arm-none-eabi-gcc" -o "$OUT/main.elf" -Wl,--section-start,.isr_vector=0x8020000 $FLAGS o/startup.o o/main.o
fi
"$GCC/arm-none-eabi-objcopy" -O binary "$OUT/main.elf" "$OUT/main.bin"
SETLEN=1 python3 board/crypto/sign.py "$OUT/main.bin" "$OUT/panda_h7.bin.signed" board/crypto/certs/debug >/dev/null
echo "$NAME ($REV): health $HH can $CH"
sha256sum "$OUT/main.bin" "$OUT/panda_h7.bin.signed" | sed "s#$T/##"
ls -la "$OUT" | awk '{print $5, $9}' | grep -E "bin|elf"
