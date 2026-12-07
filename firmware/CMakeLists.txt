cmake_minimum_required(VERSION 3.20)

if(NOT CMAKE_TOOLCHAIN_FILE)
  set(CMAKE_TOOLCHAIN_FILE ${CMAKE_CURRENT_SOURCE_DIR}/cmake/riscv-toolchain.cmake)
endif()

project(wirenode-firmware C ASM)

set(WIRENODE_BOARD "wirenode_v1_proto" CACHE STRING "Fichier de brochage board/pins_<carte>.h")
set(DEPS_DIR ${CMAKE_CURRENT_SOURCE_DIR}/deps CACHE PATH "Dépendances (scripts/fetch_deps.sh)")
set(WCH_DIR  ${DEPS_DIR}/wch-ch32v30x)
set(LWIP_DIR ${DEPS_DIR}/lwip)

if(NOT EXISTS ${WCH_DIR}/.rev OR NOT EXISTS ${LWIP_DIR}/.rev)
  message(STATUS "Dépendances absentes : exécution de scripts/fetch_deps.sh")
  execute_process(COMMAND ${CMAKE_CURRENT_SOURCE_DIR}/scripts/fetch_deps.sh
                  RESULT_VARIABLE rc)
  if(rc)
    message(FATAL_ERROR "fetch_deps.sh a échoué")
  endif()
endif()

# Version : tag git (vX.Y.Z) ou hash court
execute_process(COMMAND git describe --tags --always --dirty --match "fw-v*"
                WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}
                OUTPUT_VARIABLE GIT_DESC OUTPUT_STRIP_TRAILING_WHITESPACE ERROR_QUIET)
if(NOT GIT_DESC)
  set(GIT_DESC "dev")
endif()
set(WIRENODE_VERSION "0.1.0+${GIT_DESC}" CACHE STRING "Version du firmware")
string(SUBSTRING "${WIRENODE_VERSION}" 0 23 WIRENODE_VERSION_SHORT)

set(COMMON_FLAGS -Os -g3 -Wall -Wextra -Wno-unused-parameter -std=gnu11 --specs=picolibc.specs)
set(COMMON_DEFS CH32V30x_D8C
                BOARD_PINS_HEADER="pins_${WIRENODE_BOARD}.h"
                WIRENODE_VERSION="${WIRENODE_VERSION_SHORT}")

# ---------------- SDK WCH (bibliothèque statique) ----------------
file(GLOB WCH_PERIPH_SRC ${WCH_DIR}/Peripheral/src/*.c)
add_library(wch_sdk STATIC
  ${WCH_PERIPH_SRC}
  ${WCH_DIR}/Core/core_riscv.c
  ${WCH_DIR}/system/system_ch32v30x.c)
target_include_directories(wch_sdk PUBLIC
  ${WCH_DIR}/Peripheral/inc ${WCH_DIR}/Core ${WCH_DIR}/system
  ${CMAKE_CURRENT_SOURCE_DIR}/common)
target_compile_definitions(wch_sdk PUBLIC CH32V30x_D8C)
# Code tiers : on ne corrige pas ses avertissements
target_compile_options(wch_sdk PRIVATE -Os -g -w --specs=picolibc.specs)

# ---------------- Code commun bootloader / appli ----------------
set(COMMON_SRC
  common/startup.S
  common/crc32.c
  common/w25q.c
  common/bootctl.c
  common/iflash.c
  board/board.c)

function(wirenode_image target ldscript)
  target_include_directories(${target} PRIVATE common board)
  target_compile_definitions(${target} PRIVATE ${COMMON_DEFS})
  target_compile_options(${target} PRIVATE $<$<COMPILE_LANGUAGE:C>:${COMMON_FLAGS}>)
  target_link_libraries(${target} PRIVATE wch_sdk)
  target_link_options(${target} PRIVATE
    --specs=picolibc.specs
    # printf/scanf entiers seulement (pas de flottants dans le firmware)
    -Wl,--defsym=vfprintf=__i_vfprintf -Wl,--defsym=vfscanf=__i_vfscanf
    -L${CMAKE_CURRENT_SOURCE_DIR}/ld -T${ldscript}
    -Wl,-Map=${target}.map -Wl,--print-memory-usage)
  set_target_properties(${target} PROPERTIES SUFFIX ".elf")
  add_custom_command(TARGET ${target} POST_BUILD
    COMMAND ${CMAKE_OBJCOPY} -O binary ${target}.elf ${target}.bin
    COMMAND ${CMAKE_OBJCOPY} -O ihex   ${target}.elf ${target}.hex
    COMMAND ${CMAKE_SIZE} ${target}.elf)
endfunction()

# ---------------- Bootloader ----------------
add_executable(wirenode-boot ${COMMON_SRC} bootloader/main.c)
wirenode_image(wirenode-boot boot.ld)

# ---------------- Application ----------------
include(${CMAKE_CURRENT_SOURCE_DIR}/cmake/lwip.cmake)

add_executable(wirenode-app
  ${COMMON_SRC}
  board/console.c
  app/main.c
  app/eth_ch32v317.c
  app/ethernetif.c
  app/net.c
  app/config.c
  app/mqtt_ha.c
  app/web.c
  app/ota.c
  app/button.c
  app/io.c
  app/modbus.c
  app/onewire.c
  app/lwip/sys_arch.c
  ${LWIP_SRC})
target_include_directories(wirenode-app PRIVATE app app/lwip ${LWIP_DIR}/src/include)
wirenode_image(wirenode-app app.ld)

# ---------------- Images de sortie ----------------
find_package(Python3 REQUIRED COMPONENTS Interpreter)
add_custom_command(
  OUTPUT wirenode-app.wnimg wirenode-factory.bin
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/scripts/mkimage.py
          --app wirenode-app.bin --boot wirenode-boot.bin
          --version ${WIRENODE_VERSION_SHORT}
          --ota wirenode-app.wnimg --factory wirenode-factory.bin
  DEPENDS wirenode-app wirenode-boot ${CMAKE_CURRENT_SOURCE_DIR}/scripts/mkimage.py
  COMMENT "Génération de l'image OTA et de l'image usine")
add_custom_target(images ALL DEPENDS wirenode-app.wnimg wirenode-factory.bin)
