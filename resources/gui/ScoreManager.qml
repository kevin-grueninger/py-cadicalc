import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15
import "./Style"

Rectangle {
    id: scoreManager
    color: Style.backgroundColor
    
    property var selectedScore: null
    property var scoreResults: null
    property string selectedScoreMetadata: ""
    property var selectedScoreParameters: []
    property var selectedScoreDefaults: ({})
    property var patientScoreParameters: ({})
    
    signal scoreSelected(string scoreName)
    signal scoreCalculated(string scoreName, var results)
    
    ScoreManagerBridge {
        id: scoreManagerBridge
        
        onScoresChanged: {
            scoreListModel.clear()
            loadAvailableScores()
        }
        
        onScoreImported: function(scoreName) {
            console.log("Score imported:", scoreName)
            loadAvailableScores()
        }
        
        onScoreImportError: function(scoreName, errorMessage) {
            console.error("Score import error for", scoreName, ":", errorMessage)
            errorDialog.text = "Failed to import score '" + scoreName + "': " + errorMessage
            errorDialog.open()
        }
        
        onLoadingStarted: {
            isLoadingScores = true
            loadingProgressText = "Starting score import..."
        }
        
        onLoadingFinished: {
            isLoadingScores = false
            loadingProgressText = ""
            loadAvailableScores()
            // Force refresh parameter defaults for selected score
            refreshParameterDefaults()
        }
        
        onLoadingError: function(errorMessage) {
            isLoadingScores = false
            loadingProgressText = ""
            console.error("Score loading error:", errorMessage)
            errorDialog.text = "Failed to load scores: " + errorMessage
            errorDialog.open()
        }
        
        onLoadingProgress: function(message) {
            loadingProgressText = message
        }
        
        onSelectedScoreDefaultsChanged: {
            // Trigger UI refresh when defaults change
            console.log("Parameter defaults changed, refreshing UI...")
            refreshParameterFieldValues()
        }
        
        onScoreDetailsLoadingStarted: function(scoreName) {
            console.log("Loading score details for:", scoreName)
            isLoadingScoreDetails = true
            loadingScoreDetailsText = "Loading score details..."
        }
        
        onScoreDetailsLoaded: function(scoreName, metadataJson, parameters, defaultsJson) {
            console.log("Score details loaded for:", scoreName)
            isLoadingScoreDetails = false
            loadingScoreDetailsText = ""
            
            // Update the UI with loaded data
            selectedScoreMetadata = metadataJson
            selectedScoreParameters = parameters
            selectedScoreDefaults = JSON.parse(defaultsJson)
            
            // Update parameter field values
            Qt.callLater(function() {
                refreshParameterFieldValues()
            })
        }
        
        onScoreDetailsLoadingError: function(scoreName, errorMessage) {
            console.error("Score details loading error for", scoreName, ":", errorMessage)
            isLoadingScoreDetails = false
            loadingScoreDetailsText = ""
            errorDialog.text = "Failed to load details for score '" + scoreName + "': " + errorMessage
            errorDialog.open()
        }
    }
    
    // Loading state
    property bool isLoadingScores: false
    property string loadingProgressText: ""
    property bool isLoadingScoreDetails: false
    property string loadingScoreDetailsText: ""
    
    Component.onCompleted: {
        loadAvailableScores()
        // Auto-start background loading on startup
        forceImportScores()
    }

    function loadAvailableScores() {
        var scores = scoreManagerBridge.getAvailableScores()
        scoreListModel.clear()
        for (var i = 0; i < scores.length; i++) {
            scoreListModel.append({
                name: scores[i],
                imported: true  // After background loading, all scores should be imported
            })
        }
    }

    function forceImportScores() {
        // Use background loading instead of blocking import
        scoreManagerBridge.importAllScores()
    }
    
    function refreshParameterDefaults() {
        if (selectedScore && !isLoadingScores) {
            console.log("Refreshing parameter defaults for:", selectedScore.name)
            // Call the Python method to refresh defaults
            scoreManagerBridge.refreshParameterDefaults(selectedScore.name)
            updatePatientParameters(selectedScore.name)
            // Also immediately update the UI fields
            refreshParameterFieldValues()
        }
    }
    
    function refreshParameterFieldValues() {
        // Update all parameter input fields with current default values
        if (selectedScore && parameterRepeater && selectedScoreDefaults) {
            for (var i = 0; i < parameterRepeater.count; i++) {
                var item = parameterRepeater.itemAt(i)
                if (item) {
                    var input = item.children[1] // TextField
                    var patientValue = patientScoreParameters ? patientScoreParameters[input.parameterName] : undefined
                    var defaultValue = selectedScoreDefaults[input.parameterName]
                    var chosenValue = patientValue !== undefined ? patientValue : defaultValue
                    if (chosenValue !== undefined && chosenValue !== null) {
                        input.text = chosenValue.toString()
                        console.log("Set parameter", input.parameterName, "to value:", chosenValue)
                    }
                }
            }
        }
    }
    
    function calculateSelectedScore(parameters) {
        if (selectedScore) {
            var parametersJson = JSON.stringify(parameters)
            var resultJson = scoreManagerBridge.calculateScore(selectedScore.name, parametersJson)
            var result = JSON.parse(resultJson)
            scoreResults = result
            scoreCalculated(selectedScore.name, result)
        }
    }
    
    ListModel {
        id: scoreListModel
    }
    
    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 10
        spacing: 10
        enabled: !isLoadingScores && !isLoadingScoreDetails
        
        // Header
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 50
            color: Style.panel.backgroundColor
            border.color: Style.panel.borderColor
            border.width: Style.panel.borderWidth
            radius: Style.panel.borderRadius
            
            RowLayout {
                anchors.fill: parent
                anchors.margins: 10
                
                TText {
                    key: "k_score_management"
                    font.pixelSize: 18
                    font.bold: true
                }
                
                Item { Layout.fillWidth: true }
                
                Button {
                    text: "Force Import Scores"
                    onClicked: forceImportScores()
                }
                
                Button {
                    text: "Refresh"
                    onClicked: loadAvailableScores()
                }
            }
        }
        
        // Main content
        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 10
            
            // Score list
            Rectangle {
                Layout.preferredWidth: 300
                Layout.fillHeight: true
                color: Style.panel.backgroundColor
                border.color: Style.panel.borderColor
                border.width: Style.panel.borderWidth
                radius: Style.panel.borderRadius
                
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 10
                    
                    TText {
                        text: "Available Scores"
                        font.bold: true
                    }
                    
                    ListView {
                        id: scoreListView
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        model: scoreListModel
                        
                        delegate: Rectangle {
                            width: ListView.view.width
                            height: 60
                            color: mouseArea.containsMouse ? Style.button.backgroundColorHover : "transparent"
                            border.color: selectedScore && selectedScore.name === model.name ? Style.button.backgroundColorPressed : "transparent"
                            border.width: 2
                            radius: 5
                            
                            ColumnLayout {
                                anchors.fill: parent
                                anchors.margins: 5
                                
                                Text {
                                    text: model.name
                                    color: Style.textColor
                                    font.bold: true
                                    Layout.fillWidth: true
                                    wrapMode: Text.WordWrap
                                }
                                
                                Text {
                                    text: model.imported ? "Imported" : "Not imported"
                                    color: model.imported ? "green" : "orange"
                                    font.pixelSize: 10
                                }
                            }
                            
                            MouseArea {
                                id: mouseArea
                                anchors.fill: parent
                                hoverEnabled: true
                                
                                onClicked: {
                                    selectedScore = model
                                    scoreSelected(model.name)
                                    loadScoreDetails(model.name)
                                }
                            }
                        }
                    }
                }
            }
            
            // Score details and calculation
            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                color: Style.panel.backgroundColor
                border.color: Style.panel.borderColor
                border.width: Style.panel.borderWidth
                radius: Style.panel.borderRadius
                
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 10
                    
                    TText {
                        text: selectedScore ? selectedScore.name : "Select a score"
                        font.bold: true
                        font.pixelSize: 16
                    }
                    
                    // Loading indicator for score details
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 40
                        color: Style.panel.backgroundColor
                        visible: isLoadingScoreDetails
                        
                        RowLayout {
                            anchors.centerIn: parent
                            
                            BusyIndicator {
                                running: isLoadingScoreDetails
                            }
                            
                            Text {
                                text: loadingScoreDetailsText
                                color: Style.textColor
                            }
                        }
                    }
                    
                    ScrollView {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        
                        ColumnLayout {
                            width: parent.width
                            
                            // Score metadata
                            Rectangle {
                                Layout.fillWidth: true
                                Layout.preferredHeight: metadataText.implicitHeight + 20
                                color: Style.backgroundColor
                                border.color: Style.panel.borderColor
                                border.width: 1
                                radius: 5
                                visible: selectedScore !== null
                                
                                Text {
                                    id: metadataText
                                    anchors.fill: parent
                                    anchors.margins: 10
                                    text: selectedScoreMetadata
                                    color: Style.textColor
                                    wrapMode: Text.WordWrap
                                    font.family: "Consolas"
                                    font.pixelSize: 10
                                }
                            }
                            
                            // Parameter input
                            Rectangle {
                                Layout.fillWidth: true
                                Layout.preferredHeight: parameterColumn.implicitHeight + 20
                                color: Style.backgroundColor
                                border.color: Style.panel.borderColor
                                border.width: 1
                                radius: 5
                                visible: selectedScore !== null
                                
                                ColumnLayout {
                                    id: parameterColumn
                                    anchors.fill: parent
                                    anchors.margins: 10
                                    
                                    TText {
                                        text: "Parameters"
                                        font.bold: true
                                    }
                                    
                                    Button {
                                        text: "Load Default Values"
                                        onClicked: {
                                            refreshParameterFieldValues()
                                        }
                                    }
                                    
                                    Repeater {
                                        id: parameterRepeater
                                        model: selectedScoreParameters
                                        
                                        RowLayout {
                                            Layout.fillWidth: true
                                            
                                            TText {
                                                text: modelData + ":"
                                                Layout.preferredWidth: 120
                                            }
                                            
                                            TextField {
                                                id: parameterInput
                                                Layout.fillWidth: true
                                                placeholderText: "Enter value for " + modelData
                                                text: ""  // Will be populated by refreshParameterFieldValues()
                                                
                                                property string parameterName: modelData
                                            }
                                        }
                                    }
                                    
                                    Button {
                                        text: "Calculate Score"
                                        onClicked: {
                                            var parameters = {}
                                            var patientParams = patientScoreParameters || {}
                                            for (var i = 0; i < parameterRepeater.count; i++) {
                                                var item = parameterRepeater.itemAt(i)
                                                if (item) {
                                                    var input = item.children[1] // TextField
                                                    var value = parseFloat(input.text)
                                                    if (isNaN(value)) {
                                                        value = patientParams[input.parameterName]
                                                    }
                                                    if (value !== undefined && value !== null && !isNaN(parseFloat(value))) {
                                                        parameters[input.parameterName] = Number(value)
                                                    }
                                                }
                                            }
                                            calculateSelectedScore(parameters)
                                        }
                                    }
                                }
                            }
                            
                            // Results display
                            Rectangle {
                                Layout.fillWidth: true
                                Layout.preferredHeight: resultsText.implicitHeight + 20
                                color: Style.backgroundColor
                                border.color: Style.panel.borderColor
                                border.width: 1
                                radius: 5
                                visible: scoreResults !== null
                                
                                Text {
                                    id: resultsText
                                    anchors.fill: parent
                                    anchors.margins: 10
                                    text: scoreResults ? JSON.stringify(scoreResults, null, 2) : ""
                                    color: Style.textColor
                                    wrapMode: Text.WordWrap
                                    font.family: "Consolas"
                                    font.pixelSize: 10
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    
    // Loading overlay
    Rectangle {
        anchors.fill: parent
        color: "#80000000"
        visible: isLoadingScores
        z: 100
        
        ColumnLayout {
            anchors.centerIn: parent
            spacing: 20
            
            Rectangle {
                Layout.preferredWidth: 300
                Layout.preferredHeight: 120
                color: Style.panel.backgroundColor
                border.color: Style.panel.borderColor
                border.width: Style.panel.borderWidth
                radius: Style.panel.borderRadius
                
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 20
                    spacing: 15
                    
                    TText {
                        text: qsTr("Loading Scores...")
                        font.pixelSize: 16
                        font.bold: true
                        Layout.alignment: Qt.AlignHCenter
                    }
                    
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 6
                        color: "#E0E0E0"
                        radius: 3
                        
                        Rectangle {
                            height: parent.height
                            color: Style.accentColor
                            radius: 3
                            width: parent.width
                            
                            SequentialAnimation on width {
                                running: isLoadingScores
                                loops: Animation.Infinite
                                
                                NumberAnimation {
                                    from: 0
                                    to: parent.parent.width
                                    duration: 2000
                                    easing.type: Easing.InOutQuad
                                }
                                NumberAnimation {
                                    from: parent.parent.width
                                    to: 0
                                    duration: 2000
                                    easing.type: Easing.InOutQuad
                                }
                            }
                        }
                    }
                    
                    TText {
                        text: loadingProgressText
                        font.pixelSize: 12
                        Layout.alignment: Qt.AlignHCenter
                        wrapMode: Text.WordWrap
                        Layout.fillWidth: true
                        horizontalAlignment: Text.AlignHCenter
                    }
                }
            }
        }
    }
    
    function getScoreMetadata(scoreName) {
        return scoreManagerBridge.getScoreMetadata(scoreName)
    }
    
    function getScoreParameters(scoreName) {
        return scoreManagerBridge.getScoreParameters(scoreName)
    }
    
    function loadScoreDetails(scoreName) {
        // Clear previous results
        scoreResults = null
        updatePatientParameters(scoreName)
        
        // Use async loading to prevent UI freezing
        scoreManagerBridge.loadScoreDetailsAsync(scoreName)
    }

    function updatePatientParameters(scoreName) {
        if (typeof patientDataModel !== "undefined" && patientDataModel.is_loaded) {
            patientScoreParameters = patientDataModel.get_score_parameters(scoreName)
        } else {
            patientScoreParameters = ({})
        }
    }
    
    // Error dialog
    Dialog {
        id: errorDialog
        title: "Error"
        modal: true
        anchors.centerIn: parent
        
        property alias text: errorText.text
        
        Text {
            id: errorText
            color: Style.textColor
            wrapMode: Text.WordWrap
        }
        
        standardButtons: Dialog.Ok
    }

    Connections {
        target: typeof patientDataModel !== "undefined" ? patientDataModel : null

        onDataChanged: {
            if (selectedScore) {
                updatePatientParameters(selectedScore.name)
                refreshParameterFieldValues()
            }
        }

        onPatientLoaded: {
            if (selectedScore) {
                updatePatientParameters(selectedScore.name)
                refreshParameterFieldValues()
            }
        }
    }
}
