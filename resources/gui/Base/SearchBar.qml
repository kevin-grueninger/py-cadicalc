import QtQuick 2.15
import QtQuick.Controls 2.15
import ".." as Gui
import "../Style"


Item {
    id: searchBarWrapper
    
    property alias searchText: searchBar.text
    property bool showDropdown: false
    property var matches: null

    function fetchMatches(text) {
        // Placeholder for the function that fetches matches based on the search text
        console.log("Fetching matches for: " + text);
        var matches = mainBridge.search(text);
        if (matches) {
            searchBarWrapper.matches = matches;
            searchBarWrapper.showDropdown = true;
        } else {
            searchBarWrapper.matches = null;
            searchBarWrapper.showDropdown = false;
        }
    }

    TextEdit {
        id: searchBar
        width: parent.width
        height: 30 /// Style.searchBar.height
        font.pixelSize: Style.fontSizeDefault
        font.family: Style.fontFamily
        color: Style.textColor


        Dropdown {
            id: dropdown
            width: searchBar.width
            height: matches !== null ? Math.min(matches.length * Style.searchBar.itemHeight, Style.searchBar.maxHeight) : 0
            y: searchBar.height
            visible: showDropdown
        }

        onTextChanged: {
            if (searchBar.text.length >= 3) {
                fetchMatches(searchBar.text);
            }
        }
    }



    component Dropdown: Popup {
        width: searchBar.width
        height: Math.min(matches.length * Style.searchBar.itemHeight, Style.searchBar.maxHeight)
        visible: showDropdown

        ListView {
            model: matches
            delegate: Item {
                width: dropdown.width
                height: Style.searchBar.itemHeight
                Text {
                    text: modelData
                    font.pixelSize: Style.fontSizeDefault
                    font.family: Style.fontFamily
                    color: Style.textColor
                }
            }
        }
    }

}