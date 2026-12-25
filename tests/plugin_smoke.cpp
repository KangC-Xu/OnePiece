#include "algorithm_runner.h"
#include "main_window.h"
#include <QApplication>
#include <QSpinBox>
#include <QTextStream>
#include <cmath>

int main(int argc, char *argv[])
{
    QApplication app(argc, argv);
    QTextStream out(stdout);
    const QString root = QCoreApplication::applicationDirPath();
    PluginLoader loader;
    QStringList errors;
    loader.scan(root + "/plugins", &errors);
    for (const auto &error : errors)
        out << error << Qt::endl;
    for (const auto &name : {"traditional_vision", "point_cloud", "deep_learning"}) {
        if (!loader.findById(QString::fromLatin1(name))) {
            out << "Missing plugin: " << name << Qt::endl;
            return 1;
        }
    }

    AlgorithmRunner runner(&loader);
    const QString path = root + "/examples/shapes.png";
    const QImage image(path);
    if (image.size() != QSize(640, 480)) {
        out << "Missing or unexpected sample: " << path << Qt::endl;
        return 1;
    }
    // 依次排除圆、横条和圆角矩形，覆盖零轮廓也成功的情形。
    const int thresholds[] = {120, 165, 180, 245};
    for (int i = 0; i < 4; ++i) {
        const auto result = runner.run("traditional_vision", image, path,
            {{"method", "contour"}, {"threshold", thresholds[i]}});
        bool ok = false;
        const int found = result.values.value(QStringLiteral("轮廓数量")).toInt(&ok);
        out << "threshold " << thresholds[i] << " -> " << found << Qt::endl;
        if (!result.success || !ok || found != 3 - i || result.preview.size() != image.size()) {
            out << "Unexpected contours or preview: " << result.message << Qt::endl;
            return 1;
        }
    }
    // 非整除步长应保留最右一列和最下一行的采样点。
    QImage constant(13, 9, QImage::Format_Grayscale8);
    constant.fill(85);
    const auto sampled = runner.run("point_cloud", constant, {}, {{"sample_step", 4}});
    const double mean = sampled.values.value(QStringLiteral("平均Z")).toDouble();
    if (!sampled.success || sampled.values.value(QStringLiteral("点数量")).toInt() != 12 ||
        !std::isfinite(mean) || std::abs(mean - 85.0) > 1e-6) {
        out << "Height sample mismatch: " << mean << Qt::endl;
        return 1;
    }
    if (runner.run("traditional_vision", {}, {}, {}).success ||
        runner.run("unknown_plugin", image, path, {}).success ||
        runner.run("deep_learning", image, path, {{"model_path", root + "/missing.onnx"}}).success) {
        out << "Invalid input accepted" << Qt::endl;
        return 1;
    }
    // 使用真正的窗口和按钮，验证示例模式与日志中的计数。
    MainWindow window;
    window.setAttribute(Qt::WA_DontShowOnScreen);
    window.show();
    app.processEvents();
    auto* sample = window.findChild<QPushButton*>("runSample");
    auto* log = window.findChild<QTextEdit*>();
    if (!sample || !log)
        return 1;
    sample->click();
    app.processEvents();
    if (!log->toPlainText().contains(QStringLiteral("轮廓数量 = 3")))
        return 1;
    const QString dest = qEnvironmentVariable("ONEPIECE_TEST_PREVIEW");
    if (!dest.isEmpty() && !window.grab().save(dest))
        return 1;
    out << "Plugin smoke tests passed" << Qt::endl;
    return 0;
}
