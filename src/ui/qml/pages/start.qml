import QtQuick
import QtQuick.Controls
import QtQuick.Window
import QtQuick.Layouts
import RinUI


import QtQuick
import QtQuick.Layouts
import RinUI

FluentPage {
    ColumnLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.alignment: Qt.AlignCenter
        spacing: 16
        SettingCard {
            Layout.fillWidth: true
            title: qsTr("CCTV 新闻30分")
            description: AppCentral.status_message
        }
        PillButton {
            Layout.alignment: Qt.AlignHCenter
            text: qsTr("立即播放")
            icon.name: "ic_fluent_play_20_regular"
            checkable: false
            onClicked: AppCentral.force_play()
        }
    }
}