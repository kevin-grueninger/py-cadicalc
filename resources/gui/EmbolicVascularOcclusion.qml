import "." as Gui
import "./Base" as Base
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: evoComponent

    property var embolicVascularOcclusion

    signal valueChanged(var value)

    color: Style.panel.backgroundColor
    border.color: Style.panel.borderColor
    border.width: Style.panel.borderWidth
    radius: Style.panel.borderRadius
    Layout.fillWidth: true
    Layout.preferredHeight: evoGrid.implicitHeight + Style.defaultMargin

    GridLayout {
        id: evoGrid

        anchors.fill: parent
        anchors.margins: Style.defaultPadding
        columns: 2
        rowSpacing: Style.smallMargin
        columnSpacing: Style.defaultMargin

        TText {
            key: "k_embolic_vascular_occlusion_peripheral"
            font.bold: true
            color: Style.textColor
            Layout.fillWidth: false
            Layout.preferredWidth: 150        }

        Gui.Boolean {
            booleanValue: embolicVascularOcclusion.peripheral.data
            Layout.fillWidth: true
            Layout.preferredHeight: 50
            onValueChanged: {
                embolicVascularOcclusion.peripheral.data = value;
                evoComponent.valueChanged(embolicVascularOcclusion.peripheral.data);
            }
        }

        TText {
            key: "k_embolic_vascular_occlusion_cerebro_vascular"
            font.bold: true
            Layout.fillWidth: false
            Layout.preferredWidth: 150        }

        Gui.Boolean {
            booleanValue: embolicVascularOcclusion.cerebro_vascular.data
            Layout.fillWidth: true
            Layout.preferredHeight: 50
            onValueChanged: {
                embolicVascularOcclusion.cerebro_vascular.data = value;
                evoComponent.valueChanged(embolicVascularOcclusion.cerebro_vascular.data);
            }
        }

    }

}
