import QtQuick 2.0
import QtQuick.Controls 2.15

Rectangle {
    width: 400
    height: 300

    Button {
        text: "BCN-BIO Score"
        onClicked: {
            bcnBioBridge.calculateScore();
        }
    }

}
