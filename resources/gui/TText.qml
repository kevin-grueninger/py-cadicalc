import Gui 1.0
// Text that listens to the language changed signal
import QtQuick 2.15

Text {
    // translation key
    property string key: undefined

    function updateText() {
        if (key !== "")
            text = translate.tr(key);

    }

    // Default style properties
    color: Style.textColor
    Component.onCompleted: {
        translate.languageChanged.connect(updateText);
        if (key !== "")
            text = translate.tr(key);

    }

    font {
        family: Style.fontFamily
        pixelSize: Style.fontSizeDefault
    }

}
