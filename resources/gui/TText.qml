// Text that listens to the language changed signal
import QtQuick 2.15

Text {
    // translation key
    property string key: undefined
    
    // Default style properties
    color: Style.textColor
    font {
        family: Style.fontFamily
        pixelSize: Style.fontSizeDefault
    }

    function updateText() {
        if (key !== "")
            text = translate.tr(key);
    }

    Component.onCompleted: {
        translate.languageChanged.connect(updateText);
        if (key !== "")
            text = translate.tr(key);
    }
}
