import QtQuick 2.15


Rectangle
{

    property bool commonBorder : true

    property int lBorderwidth : 1
    property int rBorderwidth : 1
    property int tBorderwidth : 1
    property int bBorderwidth : 1

    property int borderWidth : 1

    z : -1

    property string borderColor : "white"

    color: borderColor

    anchors
    {
        left: parent.left
        right: parent.right
        top: parent.top
        bottom: parent.bottom

        topMargin    : commonBorder ? -borderWidth : -tBorderwidth
        bottomMargin : commonBorder ? -borderWidth : -bBorderwidth
        leftMargin   : commonBorder ? -borderWidth : -lBorderwidth
        rightMargin  : commonBorder ? -borderWidth : -rBorderwidth
    }
}
