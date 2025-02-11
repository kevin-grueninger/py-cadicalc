import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Item {
    property var embolicVascularOcclusion
    Layout.fillWidth: true
    ColumnLayout {
        Layout.fillWidth: true

        RowLayout {
            Layout.fillWidth: true

            Text {
                text: translate.tr("k_embolic_vascular_occlusion_peripheral")
                font.bold: true
            }

            Boolean {
                booleanValue: embolicVascularOcclusion.peripheral.data
                Layout.fillWidth: true
            }
        }
        
        RowLayout {
            Layout.fillWidth: true

            Text {
                text: translate.tr("k_embolic_vascular_occlusion_cerebro_vascular")
                font.bold: true
            }

            Boolean {
                booleanValue: embolicVascularOcclusion.cerebro_vascular.data
                Layout.fillWidth: true
            }
        }
    }

}
