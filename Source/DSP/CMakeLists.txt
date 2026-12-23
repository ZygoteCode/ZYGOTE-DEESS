# zygote_dsp: every piece of signal processing lives here, independent of JUCE and of any GUI.
# The plugin, the offline renderer and the tests all link this one library.
# Layout: DSP/ = primitives (core, filtering, analysis); Engine/ = the ZYDA subsystems
# (ZSCE, ZTPE, ZCFM, ZIG, ZDCE, ZLPE, ZSSE, ZSCI).

add_library(zygote_dsp STATIC
    Core/DspInfo.cpp
    ../Engine/ZSCI/ZydaParameters.cpp
    ../Engine/ZSCI/ParameterSpecs.cpp
    ../Engine/ZSCI/ZydaProcessor.cpp
    ../Engine/ZNSE/Models/NeuralModels.cpp
    ../Engine/ZNSE/Models/LiveNet.cpp
    ../Engine/ZNSE/Models/StudioNet.cpp
)

target_include_directories(zygote_dsp PUBLIC "${CMAKE_CURRENT_SOURCE_DIR}/..")
target_compile_features(zygote_dsp PUBLIC cxx_std_20)
if (ZYGOTE_EXPERIMENTS)
    target_compile_definitions(zygote_dsp PUBLIC ZYGOTE_EXPERIMENTS=1)
endif()
zygote_apply_compiler_options(zygote_dsp)
set_target_properties(zygote_dsp PROPERTIES FOLDER "ZYGOTE")
