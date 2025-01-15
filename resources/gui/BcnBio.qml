import QtQuick 2.0
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

RowLayout {
    id: bcnBio

    function select_model(marker1, marker2, marker3) {
        if (marker1.checked && !marker2.checked && !marker3.checked) {
            return 2;
        }
        if (!marker1.checked && marker2.checked && !marker3.checked) {
            return 3;
        }
        if (!marker1.checked && !marker2.checked && marker3.checked) {
            return 4;
        }
        if (marker1.checked && !marker2.checked && marker3.checked) {
            return 5;
        }
        if (marker1.checked && marker2.checked && !marker3.checked) {
            return 6;
        }
        if (!marker1.checked && marker2.checked && marker3.checked) {
            return 7;
        }
        if (marker1.checked && marker2.checked && marker3.checked) {
            return 8;
        }
        return 1;
    }

    Layout.fillWidth: true
    Layout.fillHeight: true

    Loader {
        id: bcnLoader

        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.alignment: Qt.AlignTop
        sourceComponent: bcnBioButton
    }

    Component {
        id: bcnBioButton

        Button {
            text: translate.phrase("k_button_settings_bcnbio")
            onClicked: {
                bcnLoader.sourceComponent = calcBcnBio;
            }
        }

    }

    Component {
        id: calcBcnBio

        ColumnLayout {
            property bool selected: false

            Row {
                Button {
                    text: translate.phrase("k_button_calc_bcnbio")
                    onClicked: {
                        var scoreBridge = patient.calculate_bcnbio(select_model(marker1, marker2, marker3));
                        patientInfo.score = scoreBridge;
                    }
                }

                Button {
                    text: translate.phrase("k_button_close")
                    onClicked: {
                        bcnLoader.sourceComponent = bcnBioButton;
                    }
                }

            }

            RowLayout {
                CheckBox {
                    id: marker1

                    text: "NT-proBNP"
                    onClicked: {
                        model.text = "Model " + select_model(marker1, marker2, marker3);
                    }
                }

                CheckBox {
                    id: marker2

                    text: "hs-cTnT"
                    onClicked: {
                        model.text = "Model " + select_model(marker1, marker2, marker3);
                    }
                }

                CheckBox {
                    id: marker3

                    text: "ST2"
                    onClicked: {
                        model.text = "Model " + select_model(marker1, marker2, marker3);
                    }
                }

                Text {
                    id: model
                    font.bold: true
                    text: "Model " + select_model(marker1, marker2, marker3)
                }

            }

        }

    }

}
