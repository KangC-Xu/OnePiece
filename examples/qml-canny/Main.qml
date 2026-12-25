import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs

ApplicationWindow {
    width: 1100
    height: 680
    minimumWidth: 700
    minimumHeight: 480
    visible: true
    title: "QML + OpenCV 边缘检测"
    color: "#f3f6f8"

    FileDialog {
        id: imageDialog
        title: "选择图片"
        nameFilters: ["图片文件 (*.png *.jpg *.jpeg *.bmp *.tif *.tiff)", "所有文件 (*)"]
        onAccepted: processor.openImage(selectedFile)
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 16

        Label {
            text: "QML + OpenCV"
            font.pixelSize: 26
            font.bold: true
            color: "#19384d"
        }
        Label {
            text: "打开图片，拖动阈值滑条，观察 Canny 边缘检测结果。"
            color: "#526b7b"
        }
        RowLayout {
            Layout.fillWidth: true
            spacing: 16
            Button {
                text: "打开图片"
                palette.buttonText: "#19384d"
                onClicked: imageDialog.open()
            }
            Label { text: "阈值：" + processor.threshold; color: "#19384d" }
            Slider {
                Layout.fillWidth: true
                from: 0
                to: 255
                stepSize: 1
                value: processor.threshold
                onMoved: processor.threshold = Math.round(value)
            }
        }
        Label {
            visible: text.length > 0
            text: processor.error
            color: "#b3261e"
            wrapMode: Text.Wrap
            Layout.fillWidth: true
        }
        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 16

            Repeater {
                model: ["原图", "边缘检测"]
                delegate: Rectangle {
                    required property int index
                    required property string modelData
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    color: "white"
                    radius: 12
                    border.color: "#dce5ea"

                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 14
                        Label {
                            text: modelData
                            font.bold: true
                            color: "#19384d"
                        }
                        Image {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            fillMode: Image.PreserveAspectFit
                            cache: false
                            source: "image://opencv/" + (index === 0 ? "original" : "edges")
                                    + "?v=" + processor.revision
                        }
                    }
                }
            }
        }
        Label {
            text: "界面由 QML 编写，图像处理由 C++ 和 OpenCV 完成。"
            color: "#718694"
        }
    }
}
