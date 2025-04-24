import Cadicalc 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

ComboBox {
    id: enumComponent

    property var enumValue

    signal valueChanged(var value)

    function sortModel(model) {
        if (model && model.length > 0)
            model.sort(function(a, b) {
            return a.localeCompare(b);
        });

    }

    onModelChanged: {
        if (model && model.length > 0)
            sortModel(model);

    }
    anchors.fill: parent
    model: value && value["variants"] ? value["variants"].concat([translate.tr("k_na")]) : []
    currentIndex: model.indexOf(value && value["value"] !== "" ? value["value"] : translate.tr("k_na"))
    onCurrentIndexChanged: {
        if (enumValue && enumValue.value)
            enumValue["value"] = model[currentIndex];
        else if (enumValue)
            enumValue["value"] = model[currentIndex];
        valueChanged(enumValue);
    }
    Component.onCompleted: {
        valueChanged(enumValue);
    }

    Connections {
        function onLanguageChanged() {
            if (enumValue && enumValue["variants"])
                model = enumValue["variants"].concat([translate.tr("k_na")]);
            else
                model = [];
            currentIndex = model.indexOf(enumValue && enumValue["value"] !== "" ? enumValue["value"] : translate.tr("k_na"));
        }

        target: translate
    }

}
