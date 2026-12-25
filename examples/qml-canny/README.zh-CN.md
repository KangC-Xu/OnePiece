# 用 Qt Quick 调试 Canny 边缘

[English](README.md) · 简体中文

左右对照原图和边缘图，拖动滑条改变低阈值，高阈值始终为低阈值的两倍。启动时会生成测试图，也可以打开本机图片。

[Main.qml](Main.qml) 负责交互，[ImageProcessor](imageprocessor.cpp) 负责读图和调用 OpenCV。Qt 图像提供器将两幅图交给 QML。此示例独立构建，不依赖 Widgets 主程序。

## Windows 上运行

准备 MSVC 2022 x64、带 Qt Quick 的 Qt 6.5 或更高版本、OpenCV 4.9 和 CMake 3.22 或更高版本。按[依赖说明](../../doc/dependencies.zh-CN.md)放好文件，在本目录运行以下命令。

```powershell
cmake -S . -B build -G "Visual Studio 17 2022" -A x64 -DCMAKE_PREFIX_PATH=C:/Qt/6.10.1/msvc2022_64
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
$env:PATH = "C:\Qt\6.10.1\msvc2022_64\bin;$env:PATH"
.\build\Release\QmlOpenCvDemo.exe
```

Qt 路径按本机安装位置修改。如果 OpenCV 另放，在配置时追加 `-DOPENCV_ROOT=C:/path/to/opencv`。[自动测试](imageprocessor_test.cpp)覆盖内置图像、阈值变化、中文路径和读取失败后保留原图。
