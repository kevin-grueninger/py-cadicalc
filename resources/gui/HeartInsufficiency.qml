import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: heartInsufficiencyComponent

    property var value

    // color: "white"
    border.color: "black"
    border.width: 1


    GridLayout {
        columns: 2
        Layout.fillWidth: true
        Layout.fillHeight: true

        TText {
            key: "k_nyha"
            font.bold: true
        }

        ComboBox {
            model: ["I", "II", "III", "IV"]
            currentIndex: model.indexOf(value.nyha_stage)
            onCurrentIndexChanged: {
                value.nyha_stage = model[currentIndex];
            }
        }

        TText {
            key: "k_treatment_in_hospital"
            font.bold: true
        }

        RowLayout {
            ComboBox {
                model: [translate.tr("k_yes"), translate.tr("k_no")]
                currentIndex: model.indexOf(value.treatment_in_hospital)
                onCurrentIndexChanged: {
                    value.treatment_in_hospital = model[currentIndex];
                }
            }

            DatePickerToggle {
                // enabled: value.treatment_in_hospital === translate.tr("k_yes")

                selectedDate: value.treatment_in_hospital.data ? value.treatment_in_hospital.data : new Date()
            }

        }

        TText {
            key: "k_first_diagnosis"
            font.bold: true
        }

        ComboBox {
            property var _data: [translate.tr("k_yes"), translate.tr("k_no")]
            model: _data
            currentIndex: model.indexOf(value.first_diagnosis)
            onCurrentIndexChanged: {
                value.first_diagnosis = model[currentIndex];
            }

            Connections {
                target: translate
                function onLanguageChanged() {
                    _data = [translate.tr("k_yes"), translate.tr("k_no")];
                }
            }

        }

    }

}
