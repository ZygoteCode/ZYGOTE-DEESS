include(Catch)

# ------------------------------------------------------------------------------
#  DSP tests: unit + regression tests of the JUCE-independent ZYDA engine
# ------------------------------------------------------------------------------
add_executable(zygote_tests
    Support/AllocationCounter.cpp
    Unit/SmokeTests.cpp
    Unit/AnalysisTests.cpp
    Unit/ClassifierTests.cpp
    Unit/EngineTests.cpp
    Unit/ProcessorTests.cpp
    Unit/OptionalStagesTests.cpp
    Unit/NeuralTests.cpp
)
target_include_directories(zygote_tests PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}")
target_link_libraries(zygote_tests PRIVATE zygote_dsp Catch2::Catch2WithMain)
zygote_apply_compiler_options(zygote_tests)
set_target_properties(zygote_tests PROPERTIES FOLDER "ZYGOTE/Tests")
catch_discover_tests(zygote_tests DISCOVERY_MODE PRE_TEST)

# ------------------------------------------------------------------------------
#  Plugin integration tests (JUCE side) and real VST3 hosting of the built bundle
# ------------------------------------------------------------------------------
if (ZYGOTE_BUILD_PLUGIN AND TARGET zygote_plugin_shared)
    add_executable(zygote_plugin_tests
        Integration/PluginProcessorTests.cpp
        Integration/PresetTests.cpp
    )
    target_link_libraries(zygote_plugin_tests PRIVATE zygote_plugin_shared Catch2::Catch2WithMain)
    set_target_properties(zygote_plugin_tests PROPERTIES FOLDER "ZYGOTE/Tests")
    catch_discover_tests(zygote_plugin_tests DISCOVERY_MODE PRE_TEST)

    add_executable(zygote_vst3_host_tests Integration/Vst3HostTests.cpp)
    target_compile_definitions(zygote_vst3_host_tests PRIVATE
        JUCE_PLUGINHOST_VST3=1 JUCE_WEB_BROWSER=0 JUCE_USE_CURL=0 JUCE_MODAL_LOOPS_PERMITTED=0
        ZYGOTE_VST3_PATH="${CMAKE_BINARY_DIR}/Source/ZygoteDeess_artefacts/$<CONFIG>/VST3/ZYGOTE DEESS.vst3")
    target_link_libraries(zygote_vst3_host_tests PRIVATE
        juce::juce_audio_processors juce::juce_recommended_config_flags Catch2::Catch2WithMain)
    add_dependencies(zygote_vst3_host_tests ZygoteDeess_VST3)
    set_target_properties(zygote_vst3_host_tests PROPERTIES FOLDER "ZYGOTE/Tests")
    catch_discover_tests(zygote_vst3_host_tests DISCOVERY_MODE PRE_TEST)
endif()
