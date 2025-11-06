import Gui 1.0
import Qt.labs.platform 1.1
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Item {
    id: reportMain

    property int rowHeight: 30
    property alias sectionListModel: sectionListView.model

    function addSection(type, content) {
        sectionListModel.append({
            "type": type,
            "content": content
        });
    }

    function clearSections() {
        sectionListModel.clear();
    }

    objectName: "reportMain"

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: Style.defaultMargin

        Title {
        }

        ReportControls {
            // Add and delete sections, save report, etc

        }

        Rectangle {
            Layout.fillWidth: true
            height: 8
            color: Style.backgroundColor
        }

        ListView {
            id: sectionListView

            Layout.fillWidth: true
            Layout.fillHeight: true
            objectName: "sectionListView"
            clip: true
            Component.onCompleted: {
                console.log("List size" + sectionListView.height);
            }

            model: ListModel {
                id: sectionModel
            }

            delegate: Section {
                required property var modelData
                required property var model
                required property string sectionType
                required property var content

                Layout.fillWidth: true
                Layout.fillHeight: true
                sectionType: modelData.type
                content: modelData.content
            }

        }

    }

    component Title: RowLayout {
        Layout.fillWidth: true
        height: 30

        Text {
            // anchors.centerIn: parent
            text: "Report"
            font.pixelSize: 20
            color: Style.textColor
        }

    }

    component ReportControls: Rectangle {
        Layout.fillWidth: true
        height: rowHeight

        RowLayout {
            Button {
                text: "New"
                onClicked: {
                    console.log("New clicked");
                    reportMain.clearSections();
                }
            }

            Button {
                text: "Add Section"
                onClicked: {
                    console.log("Add Section clicked");
                    reportMain.addSection("text", "New Section");
                }
            }

            Button {
                text: "Save"
            }

            Button {
                text: "Load"
            }

            Button {
                text: "Export"
            }

        }

    }

    component SectionHeader: Rectangle {
        id: sectionHeader

        property alias title: titleField.text

        color: Style.backgroundColor
        Layout.fillWidth: true

        RowLayout {
            width: parent.width
            height: rowHeight
            anchors.margins: Style.defaultMargin
            spacing: Style.defaultMargin

            TextField {
                id: titleField

                width: Math.max(200, parent.width * 0.5)
                text: sectionHeader.title
                font.pixelSize: 16
                color: Style.textColor
                placeholderText: "Section Title"
                selectByMouse: true
            }

            Rectangle {
                Layout.fillWidth: true
                color: Style.borderColor
            }

            Button {
                width: implicitWidth
                text: "Delete"
                onClicked: {
                    console.log("Delete section clicked");
                    sectionListView.model.remove(sectionListView.currentIndex);
                }
            }

        }

    }

    component Section: Rectangle {
        id: sectionRect

        property string sectionType
        property var content

        color: Style.secondaryColor
        border.color: Style.borderColor
        border.width: 1

        Layout.fillWidth: true
        height: contentItem.implicitHeight + 2 * Style.defaultMargin
        Component.onCompleted: {
            sectionLoader.sourceComponent = text;
        }

        ColumnLayout {
            id: contentItem

            anchors.fill: parent
            anchors.margins: Style.defaultMargin

            SectionHeader {
                Layout.fillWidth: true
                height: rowHeight
            }

            Rectangle {
                Layout.fillWidth: true
                border.color: Style.borderColor
                border.width: 1

                Loader {
                    id: sectionLoader
                }

            }

        }

        Component {
            id: text

            Text {
                text: sectionRect.content
                wrapMode: Text.Wrap
                color: Style.textColor
                font.pixelSize: 16
                padding: 4
            }

        }

    }

}
