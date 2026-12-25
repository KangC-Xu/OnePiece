add_executable(OnePieceSmoke
    plugin_smoke.cpp
    ../app/main_window.cpp
    ../app/main_window.h
    ../app/algorithm_runner.cpp
    ../app/algorithm_runner.h
    ../app/plugin_loader.cpp
    ../app/plugin_loader.h
)
target_include_directories(OnePieceSmoke PRIVATE ../app)
target_link_libraries(OnePieceSmoke PRIVATE Qt6::Core Qt6::Gui Qt6::Widgets algorithm_contracts)
set_target_properties(OnePieceSmoke PROPERTIES RUNTIME_OUTPUT_DIRECTORY "$<1:${ATP_APP_DIR}>")
add_dependencies(OnePieceSmoke AlgorithmTeachingPlatform)
add_test(NAME onepiece.plugins COMMAND OnePieceSmoke)
set_tests_properties(onepiece.plugins PROPERTIES TIMEOUT 30)
