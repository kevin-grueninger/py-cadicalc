import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Item {
    id: evoComponent

    property var embolicVascularOcclusion

    // Add signal to notify when any value changes
    signal valueChanged(var value)

    Layout.fillWidth: true

    ColumnLayout {
        Layout.fillWidth: true

        RowLayout {
            Layout.fillWidth: true

            TText {
                key: "k_embolic_vascular_occlusion_peripheral"
                font.bold: true
            }

            Boolean {
                booleanValue: embolicVascularOcclusion.peripheral.data
                Layout.fillWidth: true
                onValueChanged: {
                    embolicVascularOcclusion.peripheral.data = booleanValue;
                    evoComponent.valueChanged(embolicVascularOcclusion.cerebro_vascular.data);
                }
            }

        }

        RowLayout {
            Layout.fillWidth: true

            TText {
                key: "k_embolic_vascular_occlusion_cerebro_vascular"
                font.bold: true
            }

            Boolean {
                booleanValue: embolicVascularOcclusion.cerebro_vascular.data
                Layout.fillWidth: true
                onValueChanged: {
                    embolicVascularOcclusion.cerebro_vascular.data = booleanValue;
                    evoComponent.valueChanged(embolicVascularOcclusion.cerebro_vascular.data);
                }
            }

        }

    }

}
