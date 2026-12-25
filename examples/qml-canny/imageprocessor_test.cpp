#include "imageprocessor.h"

#include <QCoreApplication>
#include <cstdio>
#include <QDir>
#include <QTemporaryDir>

int main(int argc, char *argv[])
{
    QCoreApplication app(argc, argv);
    ImageProcessor processor;
    auto check = [](bool condition, const char *message) {
        if (!condition)
            std::fprintf(stderr, "%s\n", message);
        return condition;
    };

    if (!check(!processor.image(true).isNull() && !processor.image(false).isNull(), "内置样图未生成"))
        return 1;
    QTemporaryDir directory;
    if (!check(directory.isValid(), "无法创建临时目录"))
        return 1;
    QImage contrast(40, 40, QImage::Format_RGB888);
    contrast.fill(QColor(100, 100, 100));
    for (int y = 0; y < contrast.height(); ++y)
        for (int x = 20; x < contrast.width(); ++x)
            contrast.setPixelColor(x, y, QColor(120, 120, 120));
    const QString contrastPath = directory.filePath(QStringLiteral("contrast.png"));
    if (!check(contrast.save(contrastPath) && processor.openImage(QUrl::fromLocalFile(contrastPath)), "无法加载对比度测试图"))
        return 1;
    const int initialRevision = processor.revision();
    processor.setThreshold(255);
    const QImage highThreshold = processor.image(false);
    processor.setThreshold(0);
    if (!check(processor.revision() == initialRevision + 2, "阈值修改未触发处理") ||
        !check(highThreshold != processor.image(false), "阈值修改未改变边缘图"))
        return 1;

    const QString path = directory.filePath(QStringLiteral("中文图片.png"));
    QImage source(24, 16, QImage::Format_RGB888);
    source.fill(Qt::red);
    if (!check(source.save(path), "无法保存测试图片") ||
        !check(processor.openImage(QUrl::fromLocalFile(path)), "无法打开中文路径图片") ||
        !check(processor.image(true).convertToFormat(QImage::Format_RGB888) == source, "读取图片内容不一致") ||
        !check(processor.error().isEmpty(), "成功读取后仍有错误"))
        return 1;

    const QImage previousOriginal = processor.image(true);
    const QImage previousResult = processor.image(false);
    const int previousRevision = processor.revision();
    if (!check(!processor.openImage(QUrl::fromLocalFile(directory.filePath(QStringLiteral("不存在.png")))), "无效路径意外读取成功") ||
        !check(!processor.error().isEmpty(), "读取失败没有错误信息") ||
        !check(processor.image(true) == previousOriginal && processor.image(false) == previousResult &&
                   processor.revision() == previousRevision, "读取失败后图像发生变化"))
        return 1;
    return 0;
}
