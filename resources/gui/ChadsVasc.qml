import Gui 1.0
import QtQuick 2.0
import QtQuick.Controls 2.15

ContentRect {
    TText {
        id: scoreLabel

        key: "k_p_chads_vasc_score"
    }

    CButton {
        onClicked: {
            chadsVascBridge.calculateScore();
        }

        TText {
            key: "k_calculate"
            anchors.centerIn: parent
        }

    }

}
