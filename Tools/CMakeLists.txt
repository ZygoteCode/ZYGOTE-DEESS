# zygote_render: offline renderer driven by the Python research harness (Research/Python).
add_executable(zygote_render
    RenderTool/Main.cpp
    RenderTool/WavFile.cpp
)
target_link_libraries(zygote_render PRIVATE zygote_dsp)
zygote_apply_compiler_options(zygote_render)
set_target_properties(zygote_render PROPERTIES FOLDER "ZYGOTE")

# zygote_perf: CPU cost and latency of the DSP engine per performance mode.
add_executable(zygote_perf PerfTool/Main.cpp)
target_link_libraries(zygote_perf PRIVATE zygote_dsp)
zygote_apply_compiler_options(zygote_perf)
set_target_properties(zygote_perf PROPERTIES FOLDER "ZYGOTE")

# zygote_features: the input of the ZNSE networks, for the training scripts (the code of the plug-in, so no second version).
add_executable(zygote_features FeatureTool/Main.cpp)
target_link_libraries(zygote_features PRIVATE zygote_dsp)
zygote_apply_compiler_options(zygote_features)
set_target_properties(zygote_features PROPERTIES FOLDER "ZYGOTE")

# zygote_host: any VST3 offline on a WAV file (measurements against other de-essers).
if (ZYGOTE_BUILD_PLUGIN)
    add_executable(zygote_host HostTool/Main.cpp)
    target_compile_definitions(zygote_host PRIVATE JUCE_PLUGINHOST_VST3=1 JUCE_WEB_BROWSER=0 JUCE_USE_CURL=0 JUCE_MODAL_LOOPS_PERMITTED=0)
    target_link_libraries(zygote_host PRIVATE juce::juce_audio_processors juce::juce_audio_formats juce::juce_recommended_config_flags)
    set_target_properties(zygote_host PROPERTIES FOLDER "ZYGOTE")
endif()

# zygote_ui_snapshot: renders the editor off-screen to a PNG (UI review without a host).
if (ZYGOTE_BUILD_PLUGIN AND EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/UISnapshot/Main.cpp")
    add_executable(zygote_ui_snapshot UISnapshot/Main.cpp)
    target_link_libraries(zygote_ui_snapshot PRIVATE zygote_plugin_shared)
    set_target_properties(zygote_ui_snapshot PROPERTIES FOLDER "ZYGOTE")
endif()

# zygote_profile: sampling profiler of the engine (Windows; built by scripts\profile.ps1 with symbols).
if (WIN32)
    add_executable(zygote_profile ProfileTool/Main.cpp)
    target_link_libraries(zygote_profile PRIVATE zygote_dsp)
    zygote_apply_compiler_options(zygote_profile)
    set_target_properties(zygote_profile PROPERTIES FOLDER "ZYGOTE")
endif()
