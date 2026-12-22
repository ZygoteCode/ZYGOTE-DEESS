# ==============================================================================
#  ZYGOTE DEESS - Intelligent de-esser (ZYDA: ZYGOTE Intelligent De-Essing Architecture)
#  Root build script.
#
#  Targets
#    zygote_dsp          JUCE-independent C++20 DSP library (analysis, classification, processing)
#    ZygoteDeess         JUCE plugin (VST3, CLAP, LV2, Standalone) built on top of zygote_dsp
#    zygote_render       offline command-line renderer used by the Python research harness
#    zygote_perf         CPU and latency measurement of the DSP engine
#    zygote_tests        Catch2 unit / integration / regression tests
# ==============================================================================
cmake_minimum_required(VERSION 3.25)

project(ZygoteDeess
    VERSION 0.5.0
    DESCRIPTION "ZYGOTE DEESS - Intelligent de-esser"
    LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set_property(GLOBAL PROPERTY USE_FOLDERS ON)

if (MSVC)
    # Static runtime: the VST3 does not depend on the VC++ redistributable being installed.
    set(CMAKE_MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>")
endif()

option(ZYGOTE_BUILD_PLUGIN "Build the JUCE plugin (VST3, CLAP, LV2, Standalone)" ON)
option(ZYGOTE_BUILD_TESTS  "Build the automated tests" ON)
option(ZYGOTE_BUILD_TOOLS  "Build the offline command-line tools" ON)
option(ZYGOTE_COPY_PLUGIN  "Copy the VST3 into the system VST3 folder after building (needs admin rights)" OFF)
option(ZYGOTE_EXPERIMENTS  "Development only: ZD_KNOB reads ZD_* environment variables (never for a release)" OFF)

set(ZYGOTE_JUCE_DIR   "${CMAKE_CURRENT_SOURCE_DIR}/External/JUCE"   CACHE PATH "JUCE source directory")
set(ZYGOTE_CLAP_DIR   "${CMAKE_CURRENT_SOURCE_DIR}/External/clap-juce-extensions" CACHE PATH "clap-juce-extensions source directory (CLAP format)")
set(ZYGOTE_CATCH2_DIR "${CMAKE_CURRENT_SOURCE_DIR}/External/Catch2" CACHE PATH "Catch2 source directory")

include(cmake/ZygoteCompilerOptions.cmake)

add_subdirectory(Source/DSP)

if (ZYGOTE_BUILD_PLUGIN)
    if (NOT EXISTS "${ZYGOTE_JUCE_DIR}/CMakeLists.txt")
        message(FATAL_ERROR "JUCE not found in ${ZYGOTE_JUCE_DIR}. Run scripts/fetch_dependencies.ps1 first.")
    endif()
    add_subdirectory("${ZYGOTE_JUCE_DIR}" "${CMAKE_BINARY_DIR}/External/JUCE")
    add_subdirectory(Source)
endif()

if (ZYGOTE_BUILD_TOOLS)
    add_subdirectory(Tools)
endif()

if (ZYGOTE_BUILD_TESTS)
    if (NOT EXISTS "${ZYGOTE_CATCH2_DIR}/CMakeLists.txt")
        message(FATAL_ERROR "Catch2 not found in ${ZYGOTE_CATCH2_DIR}. Run scripts/fetch_dependencies.ps1 first.")
    endif()
    enable_testing()
    add_subdirectory("${ZYGOTE_CATCH2_DIR}" "${CMAKE_BINARY_DIR}/External/Catch2" EXCLUDE_FROM_ALL)
    list(APPEND CMAKE_MODULE_PATH "${ZYGOTE_CATCH2_DIR}/extras")
    add_subdirectory(Tests)
endif()
