import "./Style"
import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

Rectangle {
    id: scoreCalculator

    property string selectedScoreName: ""
    property var scoreResults: null
    property var parameterInputs: ({})
    property var scoreMetadata: null
    property string selectedOutputVariable: ""
    property var availableOutputVariables: []

    function loadAvailableScores() {
        var scores = scoreManagerBridge.getAvailableScores();
        scoreComboBox.model = scores;
        if (scores.length > 0 && selectedScoreName === "")
            scoreComboBox.currentIndex = 0;
    }

    function loadScoreParameters() {
        if (selectedScoreName === "")
            return;

        // Get parameters and defaults
        var parameters = scoreManagerBridge.getScoreParameters(selectedScoreName);
        var defaultsJson = scoreManagerBridge.getScoreParameterDefaults(selectedScoreName);
        var defaults = JSON.parse(defaultsJson);
        
        // Load metadata
        var metadataJson = scoreManagerBridge.getScoreMetadata(selectedScoreName);
        if (metadataJson) {
            try {
                scoreMetadata = JSON.parse(metadataJson);
            } catch (e) {
                scoreMetadata = null;
            }
        } else {
            scoreMetadata = null;
        }
        
        // Store defaults for UI
        parameterInputs = defaults;
        // Trigger UI rebuild
        parameterListModel.clear();
        for (var i = 0; i < parameters.length; i++) {
            var paramName = parameters[i];
            var defaultValue = defaults[paramName] !== undefined ? defaults[paramName] : 0;
            parameterListModel.append({
                "name": paramName,
                "defaultValue": defaultValue
            });
        }
        // Clear previous results
        scoreResults = null;
        selectedOutputVariable = "";
        availableOutputVariables = [];
    }

    function calculateScore() {
        if (selectedScoreName === "")
            return;

        // Collect parameter values from the UI text fields
        var parameters = {};
        for (var i = 0; i < parameterRepeater.count; i++) {
            var repeaterItem = parameterRepeater.itemAt(i);
            if (repeaterItem) {
                var textField = repeaterItem.children[1]; // TextField is the second child
                var paramName = parameterListModel.get(i).name;
                var value = parseFloat(textField.text);
                if (!isNaN(value))
                    parameters[paramName] = value;
            }
        }
        // Calculate score
        var parametersJson = JSON.stringify(parameters);
        var resultJson = scoreManagerBridge.calculateScore(selectedScoreName, parametersJson);
        var result = JSON.parse(resultJson);
        scoreResults = result;
        
        // Update available output variables
        updateAvailableOutputVariables();
    }

    function updateAvailableOutputVariables() {
        var variables = [];
        
        if (scoreResults) {
            // Check top-level fields
            if (scoreResults.score !== undefined) variables.push("score");
            if (scoreResults.total_score !== undefined) variables.push("total_score");
            if (scoreResults.value !== undefined) variables.push("value");
            
            // Check results sub-object
            if (scoreResults.results !== undefined) {
                var results = scoreResults.results;
                for (var key in results) {
                    var value = results[key];
                    // Only include numeric values
                    if (typeof value === 'number' && !isNaN(value)) {
                        variables.push(key);
                    }
                }
            }
            
            // Check output sub-object
            if (scoreResults.output && scoreResults.output.results) {
                var outResults = scoreResults.output.results;
                for (var outKey in outResults) {
                    var outValue = outResults[outKey];
                    if (typeof outValue === 'number' && !isNaN(outValue) && variables.indexOf(outKey) === -1) {
                        variables.push(outKey);
                    }
                }
            }
        }
        
        availableOutputVariables = variables;
        
        // Auto-select default output variable if not set
        if (selectedOutputVariable === "" && variables.length > 0) {
            selectedOutputVariable = getDefaultOutputVariable();
        }
    }
    
    function getDefaultOutputVariable() {
        if (scoreResults && scoreResults.results !== undefined) {
            var results = scoreResults.results;
            
            // BCN Bio-HF: Check for mortality values
            if (scoreResults.target_year !== undefined) {
                var targetYearKey = "mortality_" + scoreResults.target_year + "yr";
                if (results[targetYearKey] !== undefined) return targetYearKey;
                if (results.mortality_1yr !== undefined) return "mortality_1yr";
            }
            
            // Other scores by priority
            if (results.final_risk_score !== undefined) return "final_risk_score";
            if (results.final_stroke_risk !== undefined) return "final_stroke_risk";
            if (results.final_bleeding_risk !== undefined) return "final_bleeding_risk";
            if (results.total_score !== undefined) return "total_score";
            if (results.total_risk_score !== undefined) return "total_risk_score";
            if (results.total_has_bled_score !== undefined) return "total_has_bled_score";
            if (results.score !== undefined) return "score";
        }
        
        // Check top-level (backward compatibility)
        if (scoreResults) {
            if (scoreResults.score !== undefined) return "score";
            if (scoreResults.total_score !== undefined) return "total_score";
            if (scoreResults.value !== undefined) return "value";
        }
        
        return availableOutputVariables.length > 0 ? availableOutputVariables[0] : "";
    }

    function getScoreDisplayColor() {
        if (!scoreResults || scoreResults.error) {
            return "#f44336"; // Red for error
        }
        
        // PRIORITY 1: Use standardized output format if available
        if (scoreResults.output && scoreResults.output.grade && scoreResults.output.grade.color) {
            return scoreResults.output.grade.color;
        }
        
        // PRIORITY 2: Use risk category to determine color
        var riskCategory = getRiskCategory().toLowerCase();
        if (riskCategory.includes("neutral") || riskCategory.includes("unknown")) {
            return "#757575"; // Gray
        } else if (riskCategory.includes("low")) {
            return "#4caf50"; // Green
        } else if (riskCategory.includes("moderate") || riskCategory.includes("intermediate")) {
            return "#ff9800"; // Orange
        } else if (riskCategory.includes("high")) {
            return "#f44336"; // Red
        }
        
        return "#2196f3"; // Default blue
    }

    function getMainScoreValue() {
        if (!scoreResults || scoreResults.error) {
            return "N/A";
        }
        
        // PRIORITY 1: Use standardized output format if available
        if (scoreResults.output && scoreResults.output.formatted !== undefined) {
            return scoreResults.output.formatted.toString();
        }
        
        // PRIORITY 2: If user selected a specific output variable, use it
        if (selectedOutputVariable !== "") {
            if (scoreResults[selectedOutputVariable] !== undefined) {
                return formatResultValue(scoreResults[selectedOutputVariable]);
            }
            if (scoreResults.results && scoreResults.results[selectedOutputVariable] !== undefined) {
                return formatResultValue(scoreResults.results[selectedOutputVariable]);
            }
        }
        
        // PRIORITY 3: Fallback to legacy logic
        if (scoreResults.score !== undefined) {
            return formatResultValue(scoreResults.score);
        } else if (scoreResults.total_score !== undefined) {
            return formatResultValue(scoreResults.total_score);
        } else if (scoreResults.value !== undefined) {
            return formatResultValue(scoreResults.value);
        }
        
        // Try results sub-object
        if (scoreResults.results !== undefined) {
            var results = scoreResults.results;
            var fallbackKeys = ["final_risk_score", "final_stroke_risk", "final_bleeding_risk",
                               "total_score", "total_risk_score", "total_has_bled_score", "score"];
            for (var i = 0; i < fallbackKeys.length; i++) {
                if (results[fallbackKeys[i]] !== undefined) {
                    return formatResultValue(results[fallbackKeys[i]]);
                }
            }
        }
        
        return "N/A";
    }

    function getRiskCategory() {
        if (!scoreResults || scoreResults.error) {
            return "Unknown";
        }
        
        // PRIORITY 1: Use standardized output format if available
        if (scoreResults.output && scoreResults.output.grade && scoreResults.output.grade.label) {
            return scoreResults.output.grade.label;
        }
        
        // PRIORITY 2: Try to extract risk category from results
        if (scoreResults.risk_category !== undefined) {
            return scoreResults.risk_category;
        } else if (scoreResults.category !== undefined) {
            return scoreResults.category;
        }
        
        // PRIORITY 3: Check results for risk booleans
        if (scoreResults.results) {
            var results = scoreResults.results;
            if (results.very_high_risk === true) return "Very High Risk";
            if (results.high_risk === true) return "High Risk";
            if (results.moderate_risk === true || results.intermediate_risk === true) return "Moderate Risk";
            if (results.low_risk === true) return "Low Risk";
        }
        
        return "Calculated";
    }

    function getScoreDescription() {
        if (scoreMetadata && scoreMetadata.description) {
            return scoreMetadata.description;
        }
        
        // Default descriptions
        var name = selectedScoreName ? selectedScoreName.toLowerCase() : "";
        if (name.indexOf("chads") !== -1) {
            return "CHA₂DS₂-VASc score predicts stroke risk in atrial fibrillation patients.";
        } else if (name.indexOf("bled") !== -1) {
            return "HAS-BLED score estimates bleeding risk in anticoagulated patients.";
        } else if (name.indexOf("smart") !== -1) {
            return "SMART score predicts cardiovascular risk in secondary prevention.";
        } else if (name.indexOf("bcn") !== -1) {
            return "BCN Bio-HF score estimates heart failure mortality based on clinical and biomarker data.";
        }
        return "";
    }

    function formatResultValue(value) {
        if (typeof value === "boolean") {
            return value ? "Yes" : "No";
        }
        if (typeof value === "number") {
            // Format based on value magnitude
            if (Number.isInteger(value) || Math.abs(value) >= 100) {
                return value.toFixed(0);
            } else if (Math.abs(value) >= 1) {
                return value.toFixed(2);
            } else {
                return value.toFixed(4);
            }
        }
        return String(value);
    }

    function isMainOutputVariable(key) {
        var mainOutputs = [
            "final_risk_score", "final_stroke_risk", "final_bleeding_risk",
            "total_score", "total_risk_score", "total_has_bled_score",
            "mortality_1yr", "mortality_2yr", "mortality_3yr", "score"
        ];
        return mainOutputs.indexOf(key) !== -1;
    }
    
    function isRiskVariable(key) {
        return key.includes("risk") || key.includes("score") || key.includes("mortality");
    }
    
    function isBooleanRiskCategory(key) {
        return key === "low_risk" || key === "moderate_risk" || key === "intermediate_risk" || 
               key === "high_risk" || key === "very_high_risk";
    }

    color: Style.backgroundColor
    Component.onCompleted: {
        loadAvailableScores();
    }

    ScoreManagerBridge {
        id: scoreManagerBridge

        onScoresChanged: {
            loadAvailableScores();
        }
        onLoadingFinished: {
            loadAvailableScores();
        }
        Component.onCompleted: {
            // Auto-start background loading if needed
            if (!scoreManagerBridge.isLoading())
                scoreManagerBridge.importAllScores();

        }
    }

    Connections {
        function onPatientLoaded() {
            // Set default values when patient is loaded
            if (selectedScoreName !== "")
                loadScoreParameters();

        }

        target: patientDataModel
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
                        selectedScoreName = currentText;
                        loadScoreParameters();
                    }
                }
            }

        }

        // Parameters section
        GroupBox {
            title: qsTr("Input Parameters")
            Layout.fillWidth: true
            Layout.fillHeight: true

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
                                    text = model.defaultValue.toString();
                                }
                            }

                            Button {
                                text: qsTr("Reset")
                                onClicked: {
                                    valueField.text = model.defaultValue.toString();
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

            background: Rectangle {
                color: Style.panel.backgroundColor
                border.color: Style.panel.borderColor
                border.width: Style.panel.borderWidth
                radius: Style.panel.borderRadius
            }

        }

        // Calculate button
        Button {
            text: qsTr("Calculate Score")
            Layout.alignment: Qt.AlignHCenter
            Layout.preferredWidth: 200
            enabled: selectedScoreName !== "" && parameterListModel.count > 0
            onClicked: {
                calculateScore();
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
            Layout.preferredHeight: 450
            visible: scoreResults !== null

            ScrollView {
                anchors.fill: parent
                clip: true

                ColumnLayout {
                    width: parent.width
                    spacing: 15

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

                    // Success results with enhanced display
                    ColumnLayout {
                        Layout.fillWidth: true
                        visible: scoreResults && scoreResults.success
                        spacing: 15

                        // Main score display card
                        Rectangle {
                            Layout.fillWidth: true
                            Layout.preferredHeight: 100
                            color: getScoreDisplayColor()
                            radius: 8
                            
                            ColumnLayout {
                                anchors.fill: parent
                                anchors.margins: 15
                                spacing: 5
                                
                                Text {
                                    text: scoreResults && scoreResults.output && scoreResults.output.label 
                                          ? scoreResults.output.label : selectedScoreName
                                    font.bold: true
                                    font.pixelSize: 16
                                    color: "white"
                                    Layout.alignment: Qt.AlignHCenter
                                }
                                
                                Text {
                                    text: getMainScoreValue()
                                    font.bold: true
                                    font.pixelSize: 32
                                    color: "white"
                                    Layout.alignment: Qt.AlignHCenter
                                }
                                
                                Text {
                                    text: getRiskCategory()
                                    font.pixelSize: 14
                                    color: "white"
                                    opacity: 0.9
                                    Layout.alignment: Qt.AlignHCenter
                                }
                            }
                        }
                        
                        // Description
                        Rectangle {
                            Layout.fillWidth: true
                            Layout.preferredHeight: descriptionText.implicitHeight + 20
                            color: Style.panel.backgroundColor
                            border.color: Style.panel.borderColor
                            border.width: 1
                            radius: 5
                            visible: getScoreDescription() !== "" || (scoreResults && scoreResults.output_description)
                            
                            ColumnLayout {
                                anchors.fill: parent
                                anchors.margins: 10
                                spacing: 5
                                
                                Text {
                                    id: descriptionText
                                    text: getScoreDescription()
                                    color: Style.textColor
                                    wrapMode: Text.WordWrap
                                    Layout.fillWidth: true
                                    visible: getScoreDescription() !== ""
                                }
                                
                                Text {
                                    text: scoreResults && scoreResults.output_description 
                                          ? "Output: " + scoreResults.output_description : ""
                                    color: Style.textColor
                                    opacity: 0.8
                                    font.italic: true
                                    wrapMode: Text.WordWrap
                                    Layout.fillWidth: true
                                    visible: scoreResults && scoreResults.output_description
                                }
                            }
                        }
                        
                        // Output variable selector
                        RowLayout {
                            Layout.fillWidth: true
                            spacing: 10
                            visible: availableOutputVariables.length > 1
                            
                            TText {
                                text: qsTr("Display Variable:")
                                Layout.preferredWidth: 120
                            }
                            
                            ComboBox {
                                id: outputVariableSelector
                                Layout.fillWidth: true
                                model: availableOutputVariables
                                currentIndex: {
                                    var idx = availableOutputVariables.indexOf(selectedOutputVariable);
                                    return idx >= 0 ? idx : 0;
                                }
                                onCurrentTextChanged: {
                                    if (currentText !== "") {
                                        selectedOutputVariable = currentText;
                                    }
                                }
                            }
                            
                            Button {
                                text: qsTr("Reset")
                                onClicked: {
                                    selectedOutputVariable = getDefaultOutputVariable();
                                    outputVariableSelector.currentIndex = availableOutputVariables.indexOf(selectedOutputVariable);
                                }
                            }
                        }

                        Rectangle {
                            Layout.fillWidth: true
                            height: 1
                            color: Style.panel.borderColor
                        }
                        
                        // Detailed results header
                        TText {
                            text: qsTr("Detailed Results")
                            font.bold: true
                            font.pixelSize: 14
                        }

                        // Display all results with improved formatting
                        Repeater {
                            model: scoreResults && scoreResults.results ? Object.keys(scoreResults.results).sort() : []

                            delegate: RowLayout {
                                Layout.fillWidth: true
                                spacing: 10
                                
                                // Skip internal/technical fields
                                visible: !modelData.startsWith("_") && modelData !== "parameters"

                                Rectangle {
                                    Layout.preferredWidth: 8
                                    Layout.preferredHeight: 8
                                    radius: 4
                                    color: isBooleanRiskCategory(modelData) && scoreResults.results[modelData] === true
                                           ? getScoreDisplayColor() : "transparent"
                                    visible: isBooleanRiskCategory(modelData)
                                }

                                TText {
                                    text: modelData.replace(/_/g, " ") + ":"
                                    Layout.preferredWidth: 200
                                    font.bold: isMainOutputVariable(modelData)
                                    font.pixelSize: isMainOutputVariable(modelData) ? 14 : 12
                                }

                                TText {
                                    text: formatResultValue(scoreResults.results[modelData])
                                    Layout.fillWidth: true
                                    color: {
                                        if (isMainOutputVariable(modelData)) return "#00AA00";
                                        if (isBooleanRiskCategory(modelData) && scoreResults.results[modelData] === true) return getScoreDisplayColor();
                                        if (isRiskVariable(modelData)) return Style.accentColor;
                                        return Style.textColor;
                                    }
                                    font.bold: isMainOutputVariable(modelData) || (isBooleanRiskCategory(modelData) && scoreResults.results[modelData] === true)
                                    font.pixelSize: isMainOutputVariable(modelData) ? 14 : 12
                                }
                            }
                        }
                    }
                }
            }

            background: Rectangle {
                color: Style.panel.backgroundColor
                border.color: Style.panel.borderColor
                border.width: Style.panel.borderWidth
                radius: Style.panel.borderRadius
            }
        }

    }

}
