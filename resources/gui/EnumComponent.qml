import QtQuick 2.15
import QtQuick.Controls 2.15
import Cadicalc 1.0

Item {
    id: enumComponent

    property var value
    property bool editable: true

    ComboBox {
        anchors.fill: parent

        model: value["variants"].concat([translate.tr("k_na")])
        currentIndex: model.indexOf(value["value"] !== "" ? value["value"] : translate.tr("k_na"))
        enabled: enumComponent.editable
        onCurrentIndexChanged: {
            if (value.dict) {
                value.dict["value"] = model[currentIndex]
            } else {
                value["value"] = model[currentIndex]
            }
        }
    }

    Component.onCompleted: {
        console.log("EnumComponent loaded: " + value["variants"])
    }
}
