import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import RinUI

FluentWindow {
    id: appWindow
    title: qsTr("Automatic Video Player")
    width: 900
    height: 556
    // icon.name: "ic_fluent_play_20_regular"
    minimumWidth: 500
    minimumHeight: 400
    visible: true


    navigationItems: [
        {
            title: qsTr("Start"),
            icon: "ic_fluent_play_20_regular",
            page: Qt.createComponent(Qt.resolvedUrl("pages/start.qml")),
        },
        {
            title: qsTr("Schedule"),
            icon: "ic_fluent_cube_20_regular",
            page: Qt.createComponent(Qt.resolvedUrl("pages/schedule.qml")),
        },
        {
            title: qsTr("Settings"),
            icon: "ic_fluent_settings_20_regular",
            page: Qt.createComponent(Qt.resolvedUrl("pages/settings.qml")),
        }
    ]

    navigationView.navigationBar.minimumExpandWidth: width + 1
    navigationView.navigationBar.collapsed: true
}