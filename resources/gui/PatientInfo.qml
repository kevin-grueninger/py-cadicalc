// Component for displaying general patient information

import QtQuick 2.15
import QtQuick.Controls 2.15

Rectangle {
    id: patientInfo

    width: 10
    height: 10

    Column {
        id: patientInfoColumn

        spacing: 10

        Text {
            id: patientName

            text: "Name: " + patient.name
            font.bold: true
        }

        Text {
            id: patientAge

            text: "Age: " + patient.age
        }

        Text {
            id: patientGender

            text: "Gender: " + patient.gender
        }

        Text {
            id: patientDob

            text: "Date of Birth: " + patient.dob
        }

        Text {
            id: patientWeight

            text: "Weight: " + patient.weight
        }

    }

    Loader {
        id: patientLoader

        sourceComponent: patientInfoColumn
        onLoaded: {
            patientName.text = patient.name;
            patientAge.text = "Age: " + patient.age;
            patientGender.text = "Gender: " + patient.gender;
            patientDob.text = "Date of Birth: " + patient.dob;
            patientWeight.text = "Weight: " + patient.weight;
        }
    }

}
