import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import "./Style"

Rectangle {
    id: scoreCalculator
    color: Style.backgroundColor
    
    property string selectedScoreName: ""
    property var scoreResults: null
    property var parameterInputs: ({})
    
    ScoreManagerBridge {
        id: scoreManagerBridge
        
        onScoresChanged: {
            loadAvailableScores()
        }
        
        onLoadingFinished: {
            loadAvailableScores()
        }
        
        Component.onCompleted: {
            // Auto-start background loading if needed
            if (!scoreManagerBridge.isLoading()) {
                scoreManagerBridge.importAllScores()
            }
        }
    }
    
    Component.onCompleted: {
        loadAvailableScores()
    }
    
    function loadAvailableScores() {
        var scores = scoreManagerBridge.getAvailableScores()
        scoreComboBox.model = scores
        if (scores.length > 0 && selectedScoreName === "") {
            scoreComboBox.currentIndex = 0
        }
    }
    
    function loadScoreParameters() {
        if (selectedScoreName === "") {
            return
        }
        
        // Get parameters and defaults
        var parameters = scoreManagerBridge.getScoreParameters(selectedScoreName)
        var defaultsJson = scoreManagerBridge.getScoreParameterDefaults(selectedScoreName)
        var defaults = JSON.parse(defaultsJson)
        
        // Store defaults for UI
        parameterInputs = defaults
        
        // Trigger UI rebuild
        parameterListModel.clear()
        for (var i = 0; i < parameters.length; i++) {
            var paramName = parameters[i]
            var defaultValue = defaults[paramName] !== undefined ? defaults[paramName] : 0
            parameterListModel.append({
                name: paramName,
                defaultValue: defaultValue
            })
        }
        
        // Clear previous results
        scoreResults = null
    }
    
    function calculateScore() {
        if (selectedScoreName === "") {
            return
        }
        
        // Collect parameter values from the UI text fields
        var parameters = {}
        for (var i = 0; i < parameterRepeater.count; i++) {
            var repeaterItem = parameterRepeater.itemAt(i)
            if (repeaterItem) {
                var textField = repeaterItem.children[1] // TextField is the second child
                var paramName = parameterListModel.get(i).name
                var value = parseFloat(textField.text)
                if (!isNaN(value)) {
                    parameters[paramName] = value
                }
            }
        }
        
        // Calculate score
        var parametersJson = JSON.stringify(parameters)
        var resultJson = scoreManagerBridge.calculateScore(selectedScoreName, parametersJson)
        var result = JSON.parse(resultJson)
        
        scoreResults = result
    }
    
    function formatResultValue(value) {
        if (typeof value === "number") {
            return value.toFixed(4)
        }
        return value
    }
    
    ListModel {
        id: parameterListModel
    }
    
    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 15
        
        // Header
        TText {
            text: qsTr("Quick Score Calculator")
            font.pixelSize: 24
            font.bold: true
            Layout.alignment: Qt.AlignHCenter
        }
        
        TText {
            text: qsTr("Calculate cardiovascular risk scores without loading a patient")
            font.pixelSize: 12
            color: Style.textColor
            opacity: 0.7
            Layout.alignment: Qt.AlignHCenter
        }
        
        Rectangle {
            Layout.fillWidth: true
            height: 2
            color: Style.panel.borderColor
        }
        
        // Score selection
        RowLayout {
            Layout.fillWidth: true
            spacing: 10
            
            TText {
                text: qsTr("Select Score:")
                font.bold: true
                Layout.preferredWidth: 120
            }
            
            ComboBox {
                id: scoreComboBox
                Layout.fillWidth: true
                
                onCurrentTextChanged: {
                    if (currentText !== "") {
                        selectedScoreName = currentText
                        loadScoreParameters()
                    }
                }
            }
        }
        
        // Parameters section
        GroupBox {
            title: qsTr("Input Parameters")
            Layout.fillWidth: true
            Layout.fillHeight: true
            
            background: Rectangle {
                color: Style.panel.backgroundColor
                border.color: Style.panel.borderColor
                border.width: Style.panel.borderWidth
                radius: Style.panel.borderRadius
            }
            
            ScrollView {
                anchors.fill: parent
                clip: true
                
                ColumnLayout {
                    width: parent.width
                    spacing: 10
                    
                    Repeater {
                        id: parameterRepeater
                        model: parameterListModel
                        
                        delegate: RowLayout {
                            Layout.fillWidth: true
                            spacing: 10
                            
                            TText {
                                text: model.name + ":"
                                Layout.preferredWidth: 200
                                font.bold: false
                            }
                            
                            TextField {
                                id: valueField
                                Layout.fillWidth: true
                                text: model.defaultValue.toString()
                                placeholderText: qsTr("Enter value")
                                
                                Component.onCompleted: {
                                    text = model.defaultValue.toString()
                                }
                            }
                            
                            Button {
                                text: qsTr("Reset")
                                onClicked: {
                                    valueField.text = model.defaultValue.toString()
                                }
                            }
                        }
                    }
                    
                    TText {
                        visible: parameterListModel.count === 0
                        text: qsTr("Select a score to see parameters")
                        color: Style.textColor
                        opacity: 0.6
                        Layout.alignment: Qt.AlignHCenter
                        Layout.topMargin: 20
                    }
                }
            }
        }
        
        // Calculate button
        Button {
            text: qsTr("Calculate Score")
            Layout.alignment: Qt.AlignHCenter
            Layout.preferredWidth: 200
            enabled: selectedScoreName !== "" && parameterListModel.count > 0
            
            onClicked: {
                calculateScore()
            }
            
            background: Rectangle {
                color: parent.enabled ? (parent.pressed ? Style.button.backgroundColorPressed : (parent.hovered ? Style.button.backgroundColorHover : Style.button.backgroundColor)) : Style.button.backgroundColorDisabled
                border.color: Style.button.borderColor
                border.width: Style.button.borderWidth
                radius: Style.button.borderRadius
            }
            
            contentItem: Text {
                text: parent.text
                color: parent.enabled ? Style.button.textColor : Style.button.textColorDisabled
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
                font.bold: true
            }
        }
        
        // Results section
        GroupBox {
            title: qsTr("Results")
            Layout.fillWidth: true
            Layout.preferredHeight: 250
            visible: scoreResults !== null
            
            background: Rectangle {
                color: Style.panel.backgroundColor
                border.color: Style.panel.borderColor
                border.width: Style.panel.borderWidth
                radius: Style.panel.borderRadius
            }
            
            ScrollView {
                anchors.fill: parent
                clip: true
                
                ColumnLayout {
                    width: parent.width
                    spacing: 10
                    
                    // Error message
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: errorText.implicitHeight + 20
                        color: "#FFE6E6"
                        border.color: "#FF4444"
                        border.width: 2
                        radius: 5
                        visible: scoreResults && scoreResults.error
                        
                        TText {
                            id: errorText
                            anchors.fill: parent
                            anchors.margins: 10
                            text: scoreResults && scoreResults.error ? "Error: " + scoreResults.error : ""
                            color: "#CC0000"
                            wrapMode: Text.WordWrap
                        }
                    }
                    
                    // Success results
                    ColumnLayout {
                        Layout.fillWidth: true
                        visible: scoreResults && scoreResults.success
                        spacing: 5
                        
                        TText {
                            text: qsTr("Score: ") + (scoreResults ? scoreResults.score_name : "")
                            font.bold: true
                            font.pixelSize: 14
                        }
                        
                        Rectangle {
                            Layout.fillWidth: true
                            height: 1
                            color: Style.panel.borderColor
                        }
                        
                        // Display all results
                        Repeater {
                            model: scoreResults && scoreResults.results ? Object.keys(scoreResults.results) : []
                            
                            delegate: RowLayout {
                                Layout.fillWidth: true
                                
                                TText {
                                    text: modelData + ":"
                                    Layout.preferredWidth: 200
                                    font.bold: modelData.includes("score") || modelData.includes("risk")
                                }
                                
                                TText {
                                    text: formatResultValue(scoreResults.results[modelData])
                                    Layout.fillWidth: true
                                    color: modelData.includes("score") || modelData.includes("risk") ? Style.accentColor : Style.textColor
                                    font.bold: modelData.includes("score") || modelData.includes("risk")
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
