import QtQuick 2.0
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

RowLayout {
    id: bcnBio

    function select_model(marker1, marker2, marker3) {
        if (marker1.checked && !marker2.checked && !marker3.checked)
            return 2;

        if (!marker1.checked && marker2.checked && !marker3.checked)
            return 3;

        if (!marker1.checked && !marker2.checked && marker3.checked)
            return 4;

        if (marker1.checked && !marker2.checked && marker3.checked)
            return 5;

        if (marker1.checked && marker2.checked && !marker3.checked)
            return 6;

        if (!marker1.checked && marker2.checked && marker3.checked)
            return 7;

        if (marker1.checked && marker2.checked && marker3.checked)
            return 8;

        return 1;
    }

    Layout.fillWidth: true
    Layout.fillHeight: true

    Button {
        id: bcnBioButton

        text: translate.phrase("k_button_calc_bcnbio")
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.alignment: Qt.AlignTop
        onClicked: {
            bcnBioPopup.open();
        }

        TText {
            anchors.centerIn: parent
            key: "k_button_calc_bcnbio"
        }

        Popup {
            id: bcnBioPopup

            property bool selected: false

            width: 200
            height: 100
            modal: true
            focus: true
            x: bcnBioButton.x
            y: bcnBioButton.y + bcnBioButton.height
            closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
            onClosed: {
                var scoreBridge = patientDataModel.calculate_bcnbio(select_model(marker1, marker2, marker3));
                patientInfo.score = scoreBridge;
                bcnBioPopup.close();
            }

            ColumnLayout {
                anchors.fill: parent

                RowLayout {
                    Layout.alignment: Qt.AlignHCenter

                    CheckBox {
                        id: marker1

                        text: "NT-proBNP"
                        onClicked: {
                            model.text = select_model(marker1, marker2, marker3);
                        }
                    }

                    CheckBox {
                        id: marker2

                        text: "hs-cTnT"
                        onClicked: {
                            model.text = select_model(marker1, marker2, marker3);
                        }
                    }

                    CheckBox {
                        id: marker3

                        text: "ST2"
                        onClicked: {
                            model.text = select_model(marker1, marker2, marker3);
                        }
                    }

                }

                RowLayout {
                    Layout.alignment: Qt.AlignHCenter

                    TText {
                        font.bold: true
                        key: "k_model"
                    }

                    Text {
                        id: model

                        font.bold: true
                        text: select_model(marker1, marker2, marker3)
                    }

                }

            }

        }

    }

}
