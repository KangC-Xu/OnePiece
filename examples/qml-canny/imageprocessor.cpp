#include "imageprocessor.h"

#include <QImageReader>
#include <QPainter>
#include <opencv2/imgproc.hpp>

ImageProcessor::ImageProcessor(QObject *parent) : QObject(parent)
{
    QImage sample(640, 400, QImage::Format_RGB888);
    sample.fill(QColor("#e7eff5"));
    QPainter painter(&sample);
    painter.setRenderHint(QPainter::Antialiasing);
    painter.setPen(QPen(QColor("#244968"), 6));
    painter.setBrush(QColor("#63b7b1"));
    painter.drawRoundedRect(70, 70, 210, 230, 24, 24);
    painter.setBrush(QColor("#f7b85c"));
    painter.drawEllipse(350, 80, 200, 200);
    painter.drawLine(70, 340, 570, 340);
    painter.end();
    process(sample);
}

void ImageProcessor::setThreshold(int threshold)
{
    threshold = qBound(0, threshold, 255);
    if (m_threshold == threshold)
        return;
    m_threshold = threshold;
    emit thresholdChanged();
    process(m_original);
}

bool ImageProcessor::openImage(const QUrl &url)
{
    if (!url.isLocalFile()) {
        setError(QStringLiteral("请选择本地图片。"));
        return false;
    }
    QImageReader reader(url.toLocalFile());
    reader.setAutoTransform(true);
    const QImage image = reader.read();
    if (image.isNull()) {
        setError(QStringLiteral("无法读取图片：%1").arg(reader.errorString()));
        return false;
    }
    return process(image);
}

bool ImageProcessor::process(const QImage &image)
{
    try {
        const QImage rgb = image.convertToFormat(QImage::Format_RGB888);
        if (rgb.isNull()) {
            setError(QStringLiteral("无法转换图片格式。"));
            return false;
        }
        const cv::Mat input(rgb.height(), rgb.width(), CV_8UC3,
                            const_cast<uchar *>(rgb.constBits()), rgb.bytesPerLine());
        cv::Mat gray, edges;
        cv::cvtColor(input, gray, cv::COLOR_RGB2GRAY);
        cv::Canny(gray, edges, m_threshold, m_threshold * 2);
        const QImage result = QImage(edges.data, edges.cols, edges.rows, edges.step,
                                     QImage::Format_Grayscale8).copy();
        if (result.isNull()) {
            setError(QStringLiteral("无法保存处理结果。"));
            return false;
        }
        m_edges = result;
        m_original = image;
        setError(QString());
        ++m_revision;
        emit revisionChanged();
        return true;
    } catch (const cv::Exception &e) {
        setError(QStringLiteral("OpenCV 处理失败：%1").arg(QString::fromUtf8(e.what())));
        return false;
    }
}

void ImageProcessor::setError(const QString &error)
{
    if (m_error == error)
        return;
    m_error = error;
    emit errorChanged();
}

ImageProvider::ImageProvider(ImageProcessor *processor)
    : QQuickImageProvider(QQuickImageProvider::Image), m_processor(processor)
{
}

QImage ImageProvider::requestImage(const QString &id, QSize *size, const QSize &requestedSize)
{
    Q_UNUSED(requestedSize)
    const QImage image = m_processor->image(id.startsWith(QLatin1String("original")));
    if (size)
        *size = image.size();
    return image;
}
