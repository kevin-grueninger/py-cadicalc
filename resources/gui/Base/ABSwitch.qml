import QtQuick 2.15

Item {
    id: abSwitch

    property Component component_a
    property Component component_b
    property bool state: false

    function toggle() {
        if (abSwitch.state) {
            abSwitch.state = false;
            loader_a.sourceComponent = abSwitch.component_a;
        } else {
            abSwitch.state = true;
            loader_a.sourceComponent = abSwitch.component_b;
        }
    }

    Loader {
        id: loader_a

        anchors.fill: parent
        sourceComponent: abSwitch.component_a
        visible: true
    }

}
