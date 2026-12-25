# Canny edges in Qt Quick

English · [简体中文](README.zh-CN.md)

Drag one slider and compare the original image with its edges. The low threshold comes from the slider. The high threshold is twice that value. The image starts as a generated pattern, so you can explore the demo before picking a file.

[Main.qml](Main.qml) handles the controls. [ImageProcessor](imageprocessor.cpp) loads images and runs OpenCV in C++. A Qt image provider exposes both views. This is a standalone example, separate from the Widgets host.

## Build on Windows

Use MSVC 2022 x64, Qt 6.5 or later with Qt Quick, OpenCV 4.9 and CMake 3.22 or later. From this directory, with the [dependency layout](../../doc/dependencies.md) in place, run

```powershell
cmake -S . -B build -G "Visual Studio 17 2022" -A x64 -DCMAKE_PREFIX_PATH=C:/Qt/6.10.1/msvc2022_64
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
$env:PATH = "C:\Qt\6.10.1\msvc2022_64\bin;$env:PATH"
.\build\Release\QmlOpenCvDemo.exe
```

Adjust the Qt path as needed. Use `-DOPENCV_ROOT=C:/path/to/opencv` to override the default. The [test](imageprocessor_test.cpp) checks the initial image, changing thresholds, loading a Unicode path, and retaining the previous image after a load fails.
