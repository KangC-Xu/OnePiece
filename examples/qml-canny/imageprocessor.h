#pragma once

#include <QImage>
#include <QObject>
#include <QQuickImageProvider>
#include <QUrl>

class ImageProcessor : public QObject
{
    Q_OBJECT
    Q_PROPERTY(int threshold READ threshold WRITE setThreshold NOTIFY thresholdChanged)
    Q_PROPERTY(int revision READ revision NOTIFY revisionChanged)
    Q_PROPERTY(QString error READ error NOTIFY errorChanged)

public:
    explicit ImageProcessor(QObject *parent = nullptr);
    int threshold() const { return m_threshold; }
    int revision() const { return m_revision; }
    QString error() const { return m_error; }
    QImage image(bool original) const { return original ? m_original : m_edges; }

    void setThreshold(int threshold);
    Q_INVOKABLE bool openImage(const QUrl &url);

signals:
    void thresholdChanged();
    void revisionChanged();
    void errorChanged();

private:
    bool process(const QImage &image);
    void setError(const QString &error);

    QImage m_original;
    QImage m_edges;
    int m_threshold = 80;
    int m_revision = 0;
    QString m_error;
};

class ImageProvider : public QQuickImageProvider
{
public:
    explicit ImageProvider(ImageProcessor *processor);
    QImage requestImage(const QString &id, QSize *size, const QSize &requestedSize) override;

private:
    ImageProcessor *m_processor;
};
