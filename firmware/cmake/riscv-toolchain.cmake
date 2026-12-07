# Toolchain RISC-V « upstream » (pas de GCC WCH requis).
# Préfixe par défaut : paquet Ubuntu/Debian gcc-riscv64-unknown-elf + picolibc.
# Autres préfixes possibles : riscv-none-elf- (xPack), riscv-wch-elf- (MounRiver).
set(CMAKE_SYSTEM_NAME Generic)
set(CMAKE_SYSTEM_PROCESSOR riscv32)

if(NOT DEFINED RISCV_PREFIX)
  set(RISCV_PREFIX "riscv64-unknown-elf-" CACHE STRING "Préfixe de la toolchain")
endif()

set(CMAKE_C_COMPILER   ${RISCV_PREFIX}gcc)
set(CMAKE_ASM_COMPILER ${RISCV_PREFIX}gcc)
set(CMAKE_OBJCOPY      ${RISCV_PREFIX}objcopy CACHE FILEPATH "")
set(CMAKE_SIZE         ${RISCV_PREFIX}size CACHE FILEPATH "")
set(CMAKE_TRY_COMPILE_TARGET_TYPE STATIC_LIBRARY)

# QingKe V4F : RV32IMAFC. On compile en soft-float (ilp32) : pas de FPU
# utile ici, et pas de registres flottants à sauver dans les ISR.
set(RISCV_ARCH_FLAGS "-march=rv32imac_zicsr_zifencei -mabi=ilp32 -mcmodel=medlow")
set(CMAKE_C_FLAGS_INIT   "${RISCV_ARCH_FLAGS} -ffunction-sections -fdata-sections -fno-common -msmall-data-limit=8")
set(CMAKE_ASM_FLAGS_INIT "${RISCV_ARCH_FLAGS}")
set(CMAKE_EXE_LINKER_FLAGS_INIT "${RISCV_ARCH_FLAGS} -nostartfiles -Wl,--gc-sections")
