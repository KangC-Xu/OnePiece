#include "imageprocessor.h"

#include <QGuiApplication>
#include <QQmlApplicationEngine>
#include <QQmlContext>

int main(int argc, char *argv[])
{
    QGuiApplication app(argc, argv);
    ImageProcessor processor;
    QQmlApplicationEngine engine;
    engine.rootContext()->setContextProperty("processor", &processor);
    engine.addImageProvider("opencv", new ImageProvider(&processor));
    QObject::connect(&engine, &QQmlApplicationEngine::objectCreationFailed,
                     &app, [] { QCoreApplication::exit(-1); }, Qt::QueuedConnection);
    engine.loadFromModule("QmlOpenCvDemo", "Main");
    return app.exec();
}
