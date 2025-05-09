import Cadicalc 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import "." as Gui
import "./Base" as Base

Rectangle {
    id: antiplateletTherapy
    
    property var dict
    property bool editable: true
    signal valueChanged(var value)
    
    color: Style.backgroundColor
    anchors.fill: parent
    
    ColumnLayout {
        spacing: Style.defaultMargin
        anchors.fill: parent
        anchors.margins: Style.defaultPadding
        
        Rectangle {
            color: Style.panel.backgroundColor
            border.color: Style.panel.borderColor
            border.width: Style.panel.borderWidth
            radius: Style.panel.borderRadius
            Layout.fillWidth: true
            Layout.preferredHeight: therapyGrid.implicitHeight + Style.defaultMargin
            
            GridLayout {
                id: therapyGrid
                anchors.fill: parent
                anchors.margins: Style.defaultPadding
                columns: 2
                rowSpacing: Style.smallMargin
                columnSpacing: Style.defaultMargin
                
                TText {
                    key: "k_aspirin_dual_antiplatelet"
                    font.bold: true
                    color: Style.textColor
                    Layout.fillWidth: false
                    Layout.preferredWidth: 150
                }

                Base.TextField {
                    Layout.fillWidth: true
                    text: dict.aspirin_plus_dual_antiplatelet.value
                    readOnly: !editable
                }

                TText {
                    key: "k_aspirin_low_dose_doac"
                    font.bold: true
                    color: Style.textColor
                    Layout.fillWidth: false
                    Layout.preferredWidth: 150
                }

                Base.TextField {                    Layout.fillWidth: true
                    text: dict.aspirin_plus_low_dose_doac.value
                    readOnly: !editable
                }
                
                TText {
                    key: "k_aspirin"
                    font.bold: true
                    color: Style.textColor
                    Layout.fillWidth: false
                    Layout.preferredWidth: 150
                }

                Base.TextField {
                    Layout.fillWidth: true
                    text: dict.aspirin.value
                    readOnly: !editable
                }

                TText {
                    key: "k_marcumar_falithrom"
                    font.bold: true
                    color: Style.textColor
                    Layout.fillWidth: false
                    Layout.preferredWidth: 150
                }

                Base.TextField {
                    Layout.fillWidth: true
                    text: dict.marcumar_falithrom.value
                    readOnly: !editable
                }
            }
        }
    }
}
