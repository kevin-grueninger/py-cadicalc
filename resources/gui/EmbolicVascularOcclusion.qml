import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

ContentRect {
    id: evoComponent

    property var embolicVascularOcclusion

    signal valueChanged(var value)

    ColumnLayout {
        id: evoGrid

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        spacing: Style.smallMargin

        RowLayout {
            Layout.fillWidth: true

            TText {
                key: "k_embolic_vascular_occlusion_peripheral"
                font.bold: true
                color: Style.textColor
                Layout.preferredWidth: 150
            }

            Boolean {
                id: peripheralBool

                fillParentWidth: false
                booleanValue: !!(embolicVascularOcclusion && embolicVascularOcclusion.peripheral)
                onValueChanged: function(newValue) {
                    if (embolicVascularOcclusion) {
                        embolicVascularOcclusion.peripheral = newValue;
                        // Ensure the embolicVascularOcclusion object has the correct qt_type
                        embolicVascularOcclusion.qt_type = "EmbolicVascularOcclusion";
                        evoComponent.valueChanged(embolicVascularOcclusion);
                    }
                }
            }

        }

        RowLayout {
            Layout.fillWidth: true

            TText {
                key: "k_embolic_vascular_occlusion_cerebro_vascular"
                font.bold: true
                color: Style.textColor
                Layout.preferredWidth: 150
            }

            Boolean {
                id: cerebroVascularBool

                fillParentWidth: false
                booleanValue: !!(embolicVascularOcclusion && embolicVascularOcclusion.cerebro_vascular)
                onValueChanged: function(newValue) {
                    if (embolicVascularOcclusion) {
                        embolicVascularOcclusion.cerebro_vascular = newValue;
                        // Ensure the embolicVascularOcclusion object has the correct qt_type
                        embolicVascularOcclusion.qt_type = "EmbolicVascularOcclusion";
                        evoComponent.valueChanged(embolicVascularOcclusion);
                    }
                }
            }

        }

    }

}
