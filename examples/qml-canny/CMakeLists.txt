cmake_minimum_required(VERSION 3.22)
project(QmlOpenCvDemo LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
find_package(Qt6 6.5 REQUIRED COMPONENTS Quick)
qt_standard_project_setup()

qt_add_executable(QmlOpenCvDemo WIN32
    main.cpp
    imageprocessor.h
    imageprocessor.cpp
)

qt_add_qml_module(QmlOpenCvDemo
    URI QmlOpenCvDemo
    VERSION 1.0
    QML_FILES Main.qml
)

set(OPENCV_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../../3rd/opencv" CACHE PATH "OpenCV 4.9 根目录")
target_include_directories(QmlOpenCvDemo PRIVATE "${OPENCV_ROOT}/include")
target_link_libraries(QmlOpenCvDemo PRIVATE Qt6::Quick "${OPENCV_ROOT}/lib/opencv_world490.lib")

if(MSVC)
    target_compile_options(QmlOpenCvDemo PRIVATE /utf-8)
endif()

if(WIN32)
    add_custom_command(TARGET QmlOpenCvDemo POST_BUILD
        COMMAND ${CMAKE_COMMAND} -E copy_if_different
            "${OPENCV_ROOT}/bin/opencv_world490.dll"
            "$<TARGET_FILE_DIR:QmlOpenCvDemo>"
    )
endif()

include(CTest)
if(BUILD_TESTING)
    qt_add_executable(ImageProcessorTest
        imageprocessor_test.cpp
        imageprocessor.h
        imageprocessor.cpp
    )
    target_include_directories(ImageProcessorTest PRIVATE "${OPENCV_ROOT}/include")
    target_link_libraries(ImageProcessorTest PRIVATE Qt6::Quick "${OPENCV_ROOT}/lib/opencv_world490.lib")
    if(MSVC)
        target_compile_options(ImageProcessorTest PRIVATE /utf-8)
    endif()
    if(WIN32)
        add_custom_command(TARGET ImageProcessorTest POST_BUILD
            COMMAND ${CMAKE_COMMAND} -E copy_if_different
                "${OPENCV_ROOT}/bin/opencv_world490.dll"
                "$<TARGET_FILE_DIR:ImageProcessorTest>"
        )
    endif()
    add_test(NAME ImageProcessorTest COMMAND ImageProcessorTest)
    set_tests_properties(ImageProcessorTest PROPERTIES
        ENVIRONMENT_MODIFICATION "PATH=path_list_prepend:$<TARGET_FILE_DIR:Qt6::Core>"
    )
endif()
