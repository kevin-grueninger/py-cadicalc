pragma ComponentBehavior: Bound
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import Qt.labs.platform 1.1
import "../Base" as Base
import "../" as Gui

Rectangle {
    id: reportHeader
    
    property string reportTitle: ""
    property string reportAuthor: ""
    property int sectionsCount: 0
    property bool isExporting: false
    
    signal addSectionRequested()
    signal exportToPDFRequested()
    
    Layout.fillWidth: true
    Layout.preferredHeight: headerLayout.implicitHeight + Style.defaultPadding * 2
    color: Style.panel.backgroundColor
    border.color: Style.panel.borderColor
    border.width: 1
    radius: Style.borderRadius

    ColumnLayout {
        id: headerLayout
        anchors.fill: parent
        anchors.margins: Style.defaultPadding
        spacing: Style.smallMargin

        // Report Title and Controls Row
        RowLayout {
            Layout.fillWidth: true
            spacing: Style.defaultPadding

            Gui.TText {
                text: "Medical Report"
                font.bold: true
                font.pixelSize: Style.fontSizeHeader
                color: Style.textColor
            }

            Item { Layout.fillWidth: true }

            Base.CButton {
                id: pdfExportButton
                text: translate.tr("k_export_pdf") || "Export PDF"
                enabled: sectionsCount > 0 && !isExporting
                onClicked: reportHeader.exportToPDFRequested()
                
                Rectangle {
                    visible: isExporting
                    anchors.fill: parent
                    color: "transparent"
                    
                    BusyIndicator {
                        anchors.centerIn: parent
                        width: parent.height * 0.7
                        height: width
                        running: isExporting
                    }
                }
            }

            Base.CButton {
                id: addSectionButton
                objectName: "addSectionButton"
                text: translate.tr("k_add_section")
                onClicked: reportHeader.addSectionRequested()
            }
        }

        // Report Metadata Row
        RowLayout {
            Layout.fillWidth: true
            spacing: Style.defaultPadding

            Gui.TText {
                text: "Title:"
                font.bold: true
                color: Style.textColor
            }

            Base.CTextField {
                id: reportTitleField
                Layout.preferredWidth: 200
                placeholderText: "Report Title"
                text: reportHeader.reportTitle
                onTextChanged: reportHeader.reportTitle = text
            }

            Gui.TText {
                text: "Author:"
                font.bold: true
                color: Style.textColor
            }

            Base.CTextField {
                id: reportAuthorField
                Layout.preferredWidth: 150
                placeholderText: "Author Name"
                text: reportHeader.reportAuthor
                onTextChanged: reportHeader.reportAuthor = text
            }

            Item { Layout.fillWidth: true }

            Gui.TText {
                text: "Sections: " + sectionsCount
                color: Style.textColorDisabled
            }
        }
    }
}
