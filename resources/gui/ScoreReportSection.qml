import Gui 1.0
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 2.15

// Enhanced Score report section component with responsive design
Rectangle {
    id: scoreReportSection

    property var sectionData: null
    property string selectedScoreName: ""
    property var scoreResults: null
    property real responsiveScale: Math.min(1.0, Math.max(0.7, width / 400))

    function loadScoreForReport(scoreName) {
        selectedScoreName = scoreName;
        if (patientDataModel.is_loaded)
            calculateScoreFromPatient();

    }

    function getScoreDisplayColor() {
        if (!scoreResults || scoreResults.error) {
            return "#f44336"; // Red for error
        }
        
        // Use risk category to determine color
        var riskCategory = getRiskCategory().toLowerCase();
        if (riskCategory.includes("low")) {
            return "#4caf50"; // Green
        } else if (riskCategory.includes("moderate")) {
            return "#ff9800"; // Orange
        } else if (riskCategory.includes("high")) {
            return "#f44336"; // Red
        }
        
        // Default to blue
        return "#2196f3";
    }

    function getMainScoreValue() {
        if (!scoreResults || scoreResults.error) {
            return translate.tr("k_na");
        }
        
        // Try to extract main score value from results
        if (scoreResults.score !== undefined) {
            return scoreResults.score.toString();
        } else if (scoreResults.total_score !== undefined) {
            return scoreResults.total_score.toString();
        } else if (scoreResults.value !== undefined) {
            return scoreResults.value.toString();
        }
        
        return translate.tr("k_na");
    }

    function getRiskCategory() {
        if (!scoreResults || scoreResults.error) {
            return translate.tr("k_unknown");
        }
        
        // Try to extract risk category from results
        if (scoreResults.risk_category !== undefined) {
            return scoreResults.risk_category;
        } else if (scoreResults.category !== undefined) {
            return scoreResults.category;
        }
        
        // Fallback: determine based on score value
        var mainScore = parseFloat(getMainScoreValue());
        if (!isNaN(mainScore)) {
            if (mainScore <= 2) {
                return "Low Risk";
            } else if (mainScore <= 4) {
                return "Moderate Risk";
            } else {
                return "High Risk";
            }
        }
        
        return "Unknown";
    }

    function getScoreDescription() {
        if (!scoreResults || scoreResults.error) {
            return "No description available.";
        }
        
        if (scoreResults.description !== undefined) {
            return scoreResults.description;
        }
        
        // Provide default descriptions based on score name
        if (selectedScoreName.toLowerCase().includes("chads")) {
            return "CHA₂DS₂-VASc score predicts stroke risk in atrial fibrillation patients.";
        } else if (selectedScoreName.toLowerCase().includes("bled")) {
            return "HAS-BLED score estimates bleeding risk in anticoagulated patients.";
        } else if (selectedScoreName.toLowerCase().includes("smart")) {
            return "SMART score predicts cardiovascular risk in secondary prevention.";
        }
        
        return "Medical risk assessment score.";
    }

    function formatDetailedResults() {
        if (!scoreResults) {
            return translate.tr("k_no_results_available");
        }
        
        if (scoreResults.error) {
            return translate.tr("k_error") + ": " + scoreResults.error;
        }
        
        var formatted = "";
        
        // Format main results
        for (var key in scoreResults) {
            if (key !== "error" && key !== "description" && key !== "interpretation" && key !== "recommendations") {
                var value = scoreResults[key];
                if (value !== undefined && value !== null) {
                    formatted += key.replace(/_/g, " ").toUpperCase() + ": " + value + "\n";
                }
            }
        }
        
        return formatted || translate.tr("k_no_results_available");
    }

    function getInterpretation() {
        if (!scoreResults || scoreResults.error) {
            return translate.tr("k_no_interpretation_available");
        }
        
        if (scoreResults.interpretation !== undefined) {
            return scoreResults.interpretation;
        }
        
        // Provide default interpretations based on score and category
        var category = getRiskCategory().toLowerCase();
        if (selectedScoreName.toLowerCase().includes("chads")) {
            if (category.includes("low")) {
                return "Low stroke risk. Consider aspirin or no antithrombotic therapy.";
            } else if (category.includes("moderate")) {
                return "Moderate stroke risk. Consider oral anticoagulation.";
            } else if (category.includes("high")) {
                return "High stroke risk. Oral anticoagulation recommended unless contraindicated.";
            }
        } else if (selectedScoreName.toLowerCase().includes("bled")) {
            if (category.includes("low")) {
                return "Low bleeding risk. Anticoagulation can be safely initiated.";
            } else if (category.includes("moderate")) {
                return "Moderate bleeding risk. Careful monitoring required.";
            } else if (category.includes("high")) {
                return "High bleeding risk. Consider alternatives and frequent monitoring.";
            }
        }
        
        return "Consult with healthcare provider for appropriate management.";
    }

    function getRecommendations() {
        if (!scoreResults || scoreResults.error) {
            return "No recommendations available.";
        }
        
        if (scoreResults.recommendations !== undefined) {
            return scoreResults.recommendations;
        }
        
        // Provide default recommendations
        var category = getRiskCategory().toLowerCase();
        var recommendations = "";
        
        if (category.includes("low")) {
            recommendations = "• Continue current monitoring\n• Regular follow-up assessments\n• Lifestyle modifications as appropriate";
        } else if (category.includes("moderate")) {
            recommendations = "• Enhanced monitoring required\n• Consider treatment adjustments\n• Regular clinical evaluation";
        } else if (category.includes("high")) {
            recommendations = "• Immediate clinical attention\n• Treatment optimization required\n• Frequent monitoring and follow-up";
        }
        
        return recommendations || "Consult healthcare provider for personalized recommendations.";
    }

    function formatParametersUsed() {
        if (!scoreResults || scoreResults.error) {
            return "No parameters available.";
        }
        
        var formatted = "";
        var patient = patientDataModel.get_patient();
        
        if (patient) {
            formatted += "Patient Demographics:\n";
            if (patient.name) formatted += "  Name: " + patient.name + "\n";
            if (patient.age) formatted += "  Age: " + patient.age + "\n";
            if (patient.sex) formatted += "  Sex: " + patient.sex + "\n";
            
            formatted += "\nClinical Parameters:\n";
            // Add specific parameters based on score type
            for (var key in patient) {
                if (key !== "name" && key !== "age" && key !== "sex") {
                    var value = patient[key];
                    if (value !== undefined && value !== null && value !== "") {
                        formatted += "  " + key.replace(/_/g, " ") + ": " + value + "\n";
                    }
                }
            }
        }
        
        return formatted || "No parameters available.";
    }

    function calculateScoreFromPatient() {
        if (!selectedScoreName || !patientDataModel.is_loaded) {
            console.warn("Cannot calculate score: missing score name or patient data not loaded");
            return;
        }

        try {
            // Get patient data and convert to score parameters
            var patient = patientDataModel.get_patient();
            if (!patient) {
                throw new Error("Patient data is null or undefined");
            }
            
            console.log("Calculating score '" + selectedScoreName + "' for patient");
            var parameters = extractScoreParameters(patient);
            
            // Log the parameters being sent for debugging
            console.log("Score parameters:", JSON.stringify(parameters, null, 2));
            
            // Check if we have any parameters
            if (Object.keys(parameters).length === 0) {
                console.warn("No valid parameters extracted for score calculation");
                scoreResults = {
                    "error": "No valid parameters found for score calculation"
                };
                return;
            }
            
            // Calculate score
            var parametersJson = JSON.stringify(parameters);
            var resultJson = scoreManagerBridge.calculateScore(selectedScoreName, parametersJson);
            
            if (!resultJson) {
                throw new Error("Score calculation returned empty result");
            }
            
            scoreResults = JSON.parse(resultJson);
            
            // Log successful calculation
            if (scoreResults.error) {
                console.error("Score calculation error:", scoreResults.error);
            } else {
                console.log("Score calculation successful for '" + selectedScoreName + "'");
            }
            
        } catch (error) {
            console.error("Error calculating score for report:", error);
            scoreResults = {
                "error": "Score calculation failed: " + error.toString(),
                "details": "Check console for more information"
            };
        }
    }

    function extractScoreParameters(patient) {
        var parameters = {
        };
        // Extract common parameters from patient data
        if (patient.age !== undefined)
            parameters.age = parseFloat(patient.age) || 0;

        if (patient.sex !== undefined) {
            // Convert sex to numeric: "male"/"m" = 1, "female"/"f" = 0
            var sexValue = patient.sex.toString().toLowerCase();
            if (sexValue === "male" || sexValue === "m" || sexValue === "1") {
                parameters.sex = 1;
            } else if (sexValue === "female" || sexValue === "f" || sexValue === "0") {
                parameters.sex = 0;
            } else {
                parameters.sex = parseInt(patient.sex) || 0;
            }
        }

        if (patient.weight !== undefined)
            parameters.weight = parseFloat(patient.weight) || 0;

        if (patient.height !== undefined)
            parameters.height = parseFloat(patient.height) || 0;

        // Extract specific parameters based on score type
        if (selectedScoreName.toLowerCase().includes("chads")) {
            // CHA2DS2-VASc parameters - convert to numeric (0/1)
            if (patient.congestive_heart_failure !== undefined)
                parameters.congestive_heart_failure = parseInt(patient.congestive_heart_failure) || 0;

            if (patient.arterial_hypertension !== undefined)
                parameters.arterial_hypertension = parseInt(patient.arterial_hypertension) || 0;

            if (patient.diabetes_mellitus !== undefined)
                parameters.diabetes_mellitus = parseInt(patient.diabetes_mellitus) || 0;

            if (patient.stroke !== undefined)
                parameters.stroke = parseInt(patient.stroke) || 0;

            if (patient.vascular_disease !== undefined)
                parameters.vascular_disease = parseInt(patient.vascular_disease) || 0;

        } else if (selectedScoreName.toLowerCase().includes("bled")) {
            // HAS-BLED parameters - convert to numeric (0/1)
            if (patient.arterial_hypertension !== undefined)
                parameters.arterial_hypertension = parseInt(patient.arterial_hypertension) || 0;

            if (patient.chronic_kidney_insufficiency !== undefined)
                parameters.chronic_kidney_insufficiency = parseInt(patient.chronic_kidney_insufficiency) || 0;

            if (patient.chronic_liver_disease !== undefined)
                parameters.chronic_liver_disease = parseInt(patient.chronic_liver_disease) || 0;

            if (patient.previous_bleeding !== undefined)
                parameters.previous_bleeding = parseInt(patient.previous_bleeding) || 0;

            if (patient.labile_inr !== undefined)
                parameters.labile_inr = parseInt(patient.labile_inr) || 0;

            if (patient.antiplatelet_therapy !== undefined)
                parameters.antiplatelet_therapy = parseInt(patient.antiplatelet_therapy) || 0;

            if (patient.alcohol_consumption !== undefined)
                parameters.alcohol_consumption = parseInt(patient.alcohol_consumption) || 0;

        }
        return validateAndCleanParameters(parameters);
    }
    
    function validateAndCleanParameters(parameters) {
        const validatedParams = {};
        
        for (const key in parameters) {
            const value = parameters[key];
            const validatedValue = validateParameter(key, value);
            
            if (validatedValue !== null) {
                validatedParams[key] = validatedValue;
            } else {
                console.warn(`Invalid parameter ${key} with value ${value}, skipping`);
            }
        }
        
        return validatedParams;
    }
    
    function validateParameter(key, value) {
        const lowerKey = key.toLowerCase();
        
        // Convert to number if it's not already
        let numValue = typeof value === 'number' ? value : parseFloat(value);
        
        if (isNaN(numValue)) {
            // Handle special cases for non-numeric values
            if (lowerKey.includes("sex") || lowerKey.includes("male")) {
                const strValue = value.toString().toLowerCase();
                if (strValue === "male" || strValue === "m" || strValue === "1") {
                    return 1;
                } else if (strValue === "female" || strValue === "f" || strValue === "0") {
                    return 0;
                } else {
                    console.warn(`Invalid sex value: ${value}, defaulting to 0 (female)`);
                    return 0;
                }
            }
            
            // For boolean-like parameters, try to parse
            if (lowerKey.includes("previous_") || lowerKey.includes("history_") || 
                lowerKey.includes("_treatment") || lowerKey.includes("diabetes") ||
                lowerKey.includes("stroke") || lowerKey.includes("hypertension")) {
                const strValue = value.toString().toLowerCase();
                if (strValue === "true" || strValue === "yes" || strValue === "1") {
                    return 1;
                } else if (strValue === "false" || strValue === "no" || strValue === "0") {
                    return 0;
                } else {
                    console.warn(`Invalid boolean value for ${key}: ${value}, defaulting to 0`);
                    return 0;
                }
            }
            
            console.warn(`Cannot convert ${key} value '${value}' to number`);
            return null;
        }
        
        // Apply parameter-specific validation ranges
        if (lowerKey.includes("age")) {
            if (numValue < 0 || numValue > 150) {
                console.warn(`Age value ${numValue} out of range [0-150], clamping`);
                numValue = Math.max(0, Math.min(150, numValue));
            }
        } else if (lowerKey.includes("bmi")) {
            if (numValue < 10 || numValue > 50) {
                console.warn(`BMI value ${numValue} out of range [10-50], clamping`);
                numValue = Math.max(10, Math.min(50, numValue));
            }
        } else if (lowerKey.includes("systolic") || lowerKey.includes("bp")) {
            if (numValue < 50 || numValue > 250) {
                console.warn(`Blood pressure value ${numValue} out of range [50-250], clamping`);
                numValue = Math.max(50, Math.min(250, numValue));
            }
        } else if (lowerKey.includes("hemoglobin") || lowerKey.includes("hb")) {
            if (numValue < 3 || numValue > 25) {
                console.warn(`Hemoglobin value ${numValue} out of range [3-25], clamping`);
                numValue = Math.max(3, Math.min(25, numValue));
            }
        } else if (lowerKey.includes("egfr")) {
            if (numValue < 5 || numValue > 150) {
                console.warn(`eGFR value ${numValue} out of range [5-150], clamping`);
                numValue = Math.max(5, Math.min(150, numValue));
            }
        }
        
        // Ensure boolean-like parameters are 0 or 1
        if (lowerKey.includes("sex") || lowerKey.includes("male") ||
            lowerKey.includes("previous_") || lowerKey.includes("history_") ||
            lowerKey.includes("_treatment") || lowerKey.includes("diabetes") ||
            lowerKey.includes("stroke") || lowerKey.includes("hypertension")) {
            numValue = numValue > 0.5 ? 1 : 0;
        }
        
        return numValue;
    }

    color: Style.backgroundColor
    border.color: Style.panel.borderColor
    border.width: Style.panel.borderWidth
    radius: Style.panel.borderRadius

    ScoreManagerBridge {
        id: scoreManagerBridge
    }

    ColumnLayout {
        function getScoreDisplayColor() {
            if (!scoreResults || scoreResults.error)
                return "#9e9e9e";

            var scoreName = selectedScoreName.toLowerCase();
            var results = scoreResults.results;
            if (scoreName.includes("chads")) {
                if (results.total_score !== undefined) {
                    var score = results.total_score;
                    if (score === 0)
                        return "#4caf50";
 // Green for low risk
                    if (score === 1)
                        return "#ff9800";
 // Orange for intermediate
                    if (score >= 2)
                        return "#f44336";
 // Red for high risk
                }
            } else if (scoreName.includes("bled")) {
                if (results.total_score !== undefined) {
                    var score = results.total_score;
                    if (score <= 2)
                        return "#4caf50";
 // Green for low risk
                    if (score === 3)
                        return "#ff9800";
 // Orange for moderate
                    if (score >= 4)
                        return "#f44336";
 // Red for high risk
                }
            }
            return "#2196f3"; // Default blue
        }

        function getMainScoreValue() {
            if (!scoreResults || scoreResults.error || !scoreResults.results)
                return "N/A";

            var results = scoreResults.results;
            // Look for common score value fields
            if (results.total_score !== undefined)
                return results.total_score.toFixed(0) + " points";

            if (results.score !== undefined)
                return results.score.toFixed(1);

            if (results.result !== undefined)
                return results.result.toString();

            // If no obvious main score, show the first numeric result
            for (var key in results) {
                if (typeof results[key] === 'number')
                    return results[key].toFixed(1);

            }
            return "See details";
        }

        function getRiskCategory() {
            if (!scoreResults || scoreResults.error || !scoreResults.results)
                return "";

            var scoreName = selectedScoreName.toLowerCase();
            var results = scoreResults.results;
            if (scoreName.includes("chads")) {
                if (results.total_score !== undefined) {
                    var score = results.total_score;
                    if (score === 0)
                        return "LOW RISK";

                    if (score === 1)
                        return "INTERMEDIATE RISK";

                    if (score >= 2)
                        return "HIGH RISK";

                }
            } else if (scoreName.includes("bled")) {
                if (results.total_score !== undefined) {
                    var score = results.total_score;
                    if (score <= 2)
                        return "LOW BLEEDING RISK";

                    if (score === 3)
                        return "MODERATE RISK";

                    if (score >= 4)
                        return "HIGH BLEEDING RISK";

                }
            }
            return "CALCULATED";
        }

        function getScoreDescription() {
            if (!selectedScoreName)
                return "No score selected";

            var metadata = scoreManagerBridge.getScoreMetadata(selectedScoreName);
            if (!metadata)
                return "Score information not available";

            try {
                var metadataObj = JSON.parse(metadata);
                var description = "";
                if (metadataObj.description) {
                    description = metadataObj.description;
                } else {
                    // Provide basic descriptions for common scores
                    var scoreName = selectedScoreName.toLowerCase();
                    if (scoreName.includes("chads"))
                        description = "The CHA₂DS₂-VASc score is used to estimate the risk of stroke in patients with atrial fibrillation.";
                    else if (scoreName.includes("bled"))
                        description = "The HAS-BLED score estimates the bleeding risk in patients taking anticoagulation therapy.";
                    else
                        description = "Clinical risk assessment score for medical decision-making.";
                }
                if (metadataObj.reference)
                    description += "\n\nReference: " + metadataObj.reference;

                return description;
            } catch (e) {
                return "Error loading score description";
            }
        }

        function formatDetailedResults() {
            if (!scoreResults)
                return "No results available";

            if (scoreResults.error)
                return "Error: " + scoreResults.error;

            if (scoreResults.success && scoreResults.results) {
                var output = "";
                for (var key in scoreResults.results) {
                    var value = scoreResults.results[key];
                    if (typeof value === 'boolean')
                        output += key + ": " + (value ? "Yes" : "No") + "\n";
                    else if (typeof value === 'number')
                        output += key + ": " + value.toFixed(2) + "\n";
                    else
                        output += key + ": " + value + "\n";
                }
                return output;
            }
            return JSON.stringify(scoreResults, null, 2);
        }

        function formatParametersUsed() {
            if (!scoreResults || scoreResults.error || !scoreResults.parameters)
                return "No parameters available";

            var output = "";
            for (var param in scoreResults.parameters) {
                var value = scoreResults.parameters[param];
                if (typeof value === 'boolean')
                    output += param + ": " + (value ? "Yes" : "No") + "\n";
                else if (typeof value === 'number')
                    output += param + ": " + value + "\n";
                else
                    output += param + ": " + value + "\n";
            }
            return output;
        }

        function getScoreInfo() {
            if (!selectedScoreName)
                return "No score selected";

            var metadata = scoreManagerBridge.getScoreMetadata(selectedScoreName);
            if (!metadata)
                return "Score information not available";

            try {
                var metadataObj = JSON.parse(metadata);
                var info = "Score: " + selectedScoreName + "\n";
                if (metadataObj.description)
                    info += "Description: " + metadataObj.description + "\n";

                if (metadataObj.reference)
                    info += "Reference: " + metadataObj.reference + "\n";

                if (metadataObj.online_calculator)
                    info += "Online Calculator: " + metadataObj.online_calculator + "\n";

                return info;
            } catch (e) {
                return "Error parsing score metadata: " + e.toString();
            }
        }

        function formatResults() {
            if (!scoreResults)
                return "No results available";

            if (scoreResults.error)
                return "Error: " + scoreResults.error;

            if (scoreResults.success && scoreResults.results) {
                var output = "Score Results:\n\n";
                for (var key in scoreResults.results) {
                    var value = scoreResults.results[key];
                    if (typeof value === 'boolean')
                        output += key + ": " + (value ? "Yes" : "No") + "\n";
                    else if (typeof value === 'number')
                        output += key + ": " + value.toFixed(2) + "\n";
                    else
                        output += key + ": " + value + "\n";
                }
                if (scoreResults.parameters) {
                    output += "\nParameters Used:\n";
                    for (var param in scoreResults.parameters) {
                        output += param + ": " + scoreResults.parameters[param] + "\n";
                    }
                }
                return output;
            }
            return JSON.stringify(scoreResults, null, 2);
        }

        function getInterpretation() {
            if (!scoreResults || scoreResults.error || !scoreResults.results)
                return "No interpretation available";

            var scoreName = selectedScoreName.toLowerCase();
            var results = scoreResults.results;
            if (scoreName.includes("chads")) {
                if (results.total_score !== undefined) {
                    var score = results.total_score;
                    if (score === 0)
                        return "Low risk of stroke (0 points)";

                    if (score === 1)
                        return "Intermediate risk of stroke (1 point)";

                    if (score >= 2)
                        return "High risk of stroke (" + score + " points)";

                }
            } else if (scoreName.includes("bled")) {
                if (results.total_score !== undefined) {
                    var score = results.total_score;
                    if (score <= 2)
                        return "Low bleeding risk (" + score + " points)";

                    if (score === 3)
                        return "Moderate bleeding risk (" + score + " points)";

                    if (score >= 4)
                        return "High bleeding risk (" + score + " points)";

                }
            }
            return "Score calculated successfully. Please refer to clinical guidelines for interpretation.";
        }

        function getRecommendations() {
            if (!scoreResults || scoreResults.error || !scoreResults.results)
                return "No recommendations available";

            var scoreName = selectedScoreName.toLowerCase();
            var results = scoreResults.results;
            if (scoreName.includes("chads")) {
                if (results.total_score !== undefined) {
                    var score = results.total_score;
                    if (score === 0)
                        return "Consider no anticoagulation or aspirin 75-100mg daily";

                    if (score === 1)
                        return "Consider anticoagulation (Class IIa recommendation)";

                    if (score >= 2)
                        return "Anticoagulation recommended (Class I recommendation)";

                }
            } else if (scoreName.includes("bled")) {
                if (results.total_score !== undefined) {
                    var score = results.total_score;
                    if (score <= 2)
                        return "Low bleeding risk - anticoagulation generally safe";

                    if (score === 3)
                        return "Moderate bleeding risk - consider benefit/risk ratio";

                    if (score >= 4)
                        return "High bleeding risk - careful monitoring and risk mitigation required";

                }
            }
            return "Please consult clinical guidelines and consider individual patient factors for treatment decisions.";
        }

        anchors.fill: parent
        anchors.margins: 10
        spacing: 10
        Component.onCompleted: {
            if (patientDataModel.is_loaded)
                scoreManagerBridge.importAllScores();

        }

        // Enhanced Header with score selection and responsive design
        RowLayout {
            Layout.fillWidth: true
            spacing: Style.defaultPadding * scoreReportSection.responsiveScale

        TText {
            key: "k_report"
            font.bold: true
            font.pixelSize: Math.max(14, 16 * scoreReportSection.responsiveScale)
            color: Style.textColor
        }            Item {
                Layout.fillWidth: true
            }

            // Enhanced responsive ComboBox
            Rectangle {
                Layout.preferredWidth: Math.max(150, 200 * scoreReportSection.responsiveScale)
                Layout.preferredHeight: Math.max(30, Style.inputFieldHeight * scoreReportSection.responsiveScale)
                color: Style.fieldBackgroundColor
                border.color: scoreSelector.activeFocus ? Style.accentColor : Style.borderColor
                border.width: 1
                radius: Style.borderRadius

                ComboBox {
                    id: scoreSelector
                    anchors.fill: parent
                    anchors.margins: 2
                    
                    model: {
                        var scores = scoreManagerBridge.getAvailableScores();
                        return scores;
                    }
                    
                    font.pixelSize: Math.max(10, Style.fontSizeDefault * scoreReportSection.responsiveScale)
                    
                    background: Rectangle { 
                        color: "transparent" 
                    }
                    
                    onCurrentTextChanged: {
                        if (currentText)
                            loadScoreForReport(currentText);
                    }
                    
                    Component.onCompleted: {
                        if (model.length > 0) {
                            currentIndex = 0;
                            loadScoreForReport(model[0]);
                        }
                    }
                }
            }

            // Enhanced responsive Button
            Rectangle {
                Layout.preferredWidth: Math.max(80, 100 * scoreReportSection.responsiveScale)
                Layout.preferredHeight: Math.max(30, Style.inputFieldHeight * scoreReportSection.responsiveScale)
                color: recalcButton.pressed ? Style.accentColor : Style.button.backgroundColor
                border.color: Style.button.borderColor
                border.width: 1
                radius: Style.borderRadius
                enabled: selectedScoreName !== "" && patientDataModel.is_loaded

                Button {
                    id: recalcButton
                    anchors.fill: parent
                    anchors.margins: 1
                    text: translate.tr("k_recalculate")
                    font.pixelSize: Math.max(9, Style.fontSizeSmall * scoreReportSection.responsiveScale)
                    background: Rectangle { color: "transparent" }
                    onClicked: calculateScoreFromPatient()
                    enabled: selectedScoreName !== "" && patientDataModel.is_loaded
                }
            }

        }

        // Enhanced responsive main score display
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: Math.max(100, 120 * scoreReportSection.responsiveScale)
            color: getScoreDisplayColor()
            border.color: Style.panel.borderColor
            border.width: 2
            radius: Math.max(6, 8 * scoreReportSection.responsiveScale)
            visible: scoreResults && !scoreResults.error

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: Math.max(10, 15 * scoreReportSection.responsiveScale)
                spacing: Math.max(3, 5 * scoreReportSection.responsiveScale)

                TText {
                    text: selectedScoreName
                    font.bold: true
                    font.pixelSize: Math.max(14, 18 * scoreReportSection.responsiveScale)
                    color: "white"
                    Layout.alignment: Qt.AlignHCenter
                }

            Text {
                text: getMainScoreValue()
                font.bold: true
                font.pixelSize: Math.max(24, 32 * scoreReportSection.responsiveScale)
                color: "white"
                Layout.alignment: Qt.AlignHCenter
            }                TText {
                    text: getRiskCategory()
                    font.bold: true
                    font.pixelSize: Math.max(10, 14 * scoreReportSection.responsiveScale)
                    color: "white"
                    Layout.alignment: Qt.AlignHCenter
                }

            }

        }

        // Enhanced responsive score description and metadata
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: Math.max(60, Math.max(80 * scoreReportSection.responsiveScale, scoreDescriptionText.implicitHeight + 20))
            color: Style.backgroundColor
            border.color: Style.panel.borderColor
            border.width: 1
            radius: Math.max(3, 5 * scoreReportSection.responsiveScale)

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: Math.max(8, 10 * scoreReportSection.responsiveScale)
                spacing: Math.max(3, 5 * scoreReportSection.responsiveScale)

                TText {
                    key: "k_description"
                    font.bold: true
                    font.pixelSize: Math.max(10, 12 * scoreReportSection.responsiveScale)
                }

                Text {
                    id: scoreDescriptionText
                    Layout.fillWidth: true
                    text: getScoreDescription()
                    color: Style.textColor
                    wrapMode: Text.WordWrap
                    font.pixelSize: Math.max(9, 11 * scoreReportSection.responsiveScale)
                    lineHeight: 1.2
                }

            }

            // Clinical interpretation and recommendations
            ScrollView {
                Layout.fillWidth: true
                Layout.fillHeight: true

                ColumnLayout {
                    width: parent.width
                    spacing: 10

                    // Enhanced responsive detailed results
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: Math.max(80, Math.max(100 * scoreReportSection.responsiveScale, detailedResultsText.implicitHeight + 40))
                        color: scoreResults && scoreResults.error ? "#ffebee" : Style.backgroundColor
                        border.color: scoreResults && scoreResults.error ? "#f44336" : Style.panel.borderColor
                        border.width: 1
                        radius: Math.max(3, 5 * scoreReportSection.responsiveScale)

                        ColumnLayout {
                            anchors.fill: parent
                            anchors.margins: Math.max(8, 10 * scoreReportSection.responsiveScale)
                            spacing: Math.max(3, 5 * scoreReportSection.responsiveScale)

                    TText {
                        key: scoreResults && scoreResults.error ? "k_error" : "k_detailed_results"
                        font.bold: true
                        font.pixelSize: Math.max(10, 12 * scoreReportSection.responsiveScale)
                        color: scoreResults && scoreResults.error ? "#f44336" : Style.textColor
                    }                            ScrollView {
                                Layout.fillWidth: true
                                Layout.fillHeight: true
                                clip: true
                                visible: detailedResultsText.implicitHeight > 60

                                Text {
                                    id: detailedResultsText
                                    width: parent.width
                                    text: formatDetailedResults()
                                    color: scoreResults && scoreResults.error ? "#f44336" : Style.textColor
                                    wrapMode: Text.WordWrap
                                    font.family: "Consolas, Monaco, monospace"
                                    font.pixelSize: Math.max(8, 10 * scoreReportSection.responsiveScale)
                                    lineHeight: 1.3
                                }
                            }

                            Text {
                                id: detailedResultsTextShort
                                Layout.fillWidth: true
                                text: formatDetailedResults()
                                color: scoreResults && scoreResults.error ? "#f44336" : Style.textColor
                                wrapMode: Text.WordWrap
                                font.family: "Consolas, Monaco, monospace"
                                font.pixelSize: Math.max(8, 10 * scoreReportSection.responsiveScale)
                                lineHeight: 1.3
                                visible: detailedResultsText.implicitHeight <= 60
                            }

                        }

                    }

                    // Clinical interpretation
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: interpretationText.implicitHeight + 40
                        color: "#e3f2fd"
                        border.color: "#1976d2"
                        border.width: 1
                        radius: 5
                        visible: scoreResults && !scoreResults.error

                        ColumnLayout {
                            anchors.fill: parent
                            anchors.margins: 10
                            spacing: 5

                            TText {
                                key: "k_clinical_interpretation"
                                font.bold: true
                                font.pixelSize: 12
                                color: "#1976d2"
                            }

                            Text {
                                id: interpretationText

                                Layout.fillWidth: true
                                text: getInterpretation()
                                color: "#1565c0"
                                wrapMode: Text.WordWrap
                                font.pixelSize: 11
                            }

                        }

                    }

                    // Recommendations
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: recommendationsText.implicitHeight + 40
                        color: "#e8f5e8"
                        border.color: "#4caf50"
                        border.width: 1
                        radius: 5
                        visible: scoreResults && !scoreResults.error

                        ColumnLayout {
                            anchors.fill: parent
                            anchors.margins: 10
                            spacing: 5

                            TText {
                                key: "k_clinical_recommendations"
                                font.bold: true
                                font.pixelSize: 12
                                color: "#388e3c"
                            }

                            Text {
                                id: recommendationsText

                                Layout.fillWidth: true
                                text: getRecommendations()
                                color: "#2e7d32"
                                wrapMode: Text.WordWrap
                                font.pixelSize: 11
                            }

                        }

                    }

                    // Parameters used
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: parametersText.implicitHeight + 40
                        color: "#fff3e0"
                        border.color: "#ff9800"
                        border.width: 1
                        radius: 5
                        visible: scoreResults && !scoreResults.error

                        ColumnLayout {
                            anchors.fill: parent
                            anchors.margins: 10
                            spacing: 5

                            TText {
                                key: "k_parameters_used_in_calculation"
                                font.bold: true
                                font.pixelSize: 12
                                color: "#ef6c00"
                            }

                            Text {
                                id: parametersText

                                Layout.fillWidth: true
                                text: formatParametersUsed()
                                color: "#e65100"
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
