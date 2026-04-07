# Defines the CMake commands/policies
cmake_minimum_required(VERSION 3.15)

# Set the project name
project(LTFATPY C)

# Default to Release build
if(NOT DEFINED CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release CACHE STRING
        "Choose the type of build: None Debug Release RelWithDebInfo MinSizeRel.")
endif()

#### Set global variables
set(CMAKE_MODULE_PATH ${CMAKE_MODULE_PATH} ${CMAKE_CURRENT_LIST_DIR}/cmake-modules)

# Default FFTW root to Homebrew on arm64 macOS
if(APPLE)
    execute_process(COMMAND brew --prefix fftw
        OUTPUT_VARIABLE BREW_FFTW_PREFIX
        OUTPUT_STRIP_TRAILING_WHITESPACE
        ERROR_QUIET)
    if(BREW_FFTW_PREFIX)
        set(FFTW_ROOT "${BREW_FFTW_PREFIX}" CACHE PATH "FFTW lib folder")
    else()
        set(FFTW_ROOT "/opt/homebrew" CACHE PATH "FFTW lib folder")
    endif()
else()
    set(FFTW_ROOT "/usr/lib" CACHE PATH "FFTW lib folder")
endif()

set(LTFATPY_DIR "${CMAKE_SOURCE_DIR}/ltfatpy")
set(CKERNEL_DIR "${CMAKE_SOURCE_DIR}/ltfat_C_kernel")

#### Find FFTW
find_package(FFTW REQUIRED)
message("FFTW found")
include_directories(${FFTW_INCLUDE_DIR})

### Find BLAS/LAPACK (prefer OpenBLAS on macOS arm64)
if(APPLE)
    execute_process(COMMAND brew --prefix openblas
        OUTPUT_VARIABLE BREW_OPENBLAS_PREFIX
        OUTPUT_STRIP_TRAILING_WHITESPACE
        ERROR_QUIET)
    if(BREW_OPENBLAS_PREFIX)
        set(LAPACK_LIBRARIES "${BREW_OPENBLAS_PREFIX}/lib/libopenblas.dylib")
        set(BLAS_LIBRARIES "${BREW_OPENBLAS_PREFIX}/lib/libopenblas.dylib")
        include_directories("${BREW_OPENBLAS_PREFIX}/include")
        message("OpenBLAS found at ${BREW_OPENBLAS_PREFIX}")
    else()
        find_package(LAPACK REQUIRED)
    endif()
else()
    find_package(LAPACK REQUIRED)
endif()
message("LAPACK_LIBRARIES : ${LAPACK_LIBRARIES}")

### Build c kernel
add_subdirectory(${CKERNEL_DIR})

#### uninstall target
configure_file(
    "${CMAKE_SOURCE_DIR}/cmake-modules/cmake_uninstall.cmake.in"
    "${CMAKE_CURRENT_BINARY_DIR}/cmake_uninstall.cmake"
    IMMEDIATE @ONLY)

add_custom_target(uninstall COMMAND ${CMAKE_COMMAND}
                   -P ${CMAKE_CURRENT_BINARY_DIR}/cmake_uninstall.cmake)
