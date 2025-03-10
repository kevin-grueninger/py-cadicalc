import QtQuick 2.15

Rectangle {
    id: rule

    property string identifier: "This is the identifier\n it is a dot separated string\n denoting the variable this\n rule is applied to"
    property string expression: "This is the expression text it contains the parsed expression\n that is used to evaluate the rule"
    property int divider_width: 0
    property color border_color: "black"
    property int id_width: 150
    property int expression_width: (width - id_width - divider_width)

    anchors.fill: parent
    color: "#ffffff"

    Rectangle {
        id: identTextRect

        color: "#ffffff"
        width: rule.id_width
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        anchors.left: parent.left

        Text {
            id: identText

            leftPadding: 10
            anchors.fill: parent
            text: rule.identifier
            font.bold: true
            font.pixelSize: 12
            verticalAlignment: Text.AlignVCenter
            font.weight: Font.Normal
            fontSizeMode: Text.Fit

            MouseArea {
                id: identMuseArea

                anchors.fill: parent
            }

        }

    }

    Rectangle {
        id: borderRect

        visible: rule.divider_width > 0
        color: rule.border_color
        width: rule.divider_width
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        anchors.left: identTextRect.right
    }

    Rectangle {
        id: rectangle

        color: "#ffffff"
        width: rule.expression_width
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        anchors.left: borderRect.right

        Text {
            id: expressionText

            leftPadding: 10
            anchors.fill: parent
            text: rule.expression
            font.bold: true
            font.pixelSize: 12
            horizontalAlignment: Text.AlignLeft
            verticalAlignment: Text.AlignVCenter
            font.weight: Font.Normal
            fontSizeMode: Text.Fit

            MouseArea {
                id: expressionMouseArea

                anchors.fill: parent
            }

        }

    }

}
