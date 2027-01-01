import QtQuick
import QtQuick.Controls
import QtQuick.Window
import QtQuick.Layouts
import RinUI

FluentPage {
    id: schedulePage
    ColumnLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        spacing: 12
        Text {
            text: qsTr("新闻30分自动播放计划")
            font.pixelSize: 20
        }
        ListView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 8
            model: AppCentral.schedule_model
            delegate: SettingCard {
                required property var modelData
                width: ListView.view.width
                title: modelData.program
                description: qsTr("%1  ·  %2  ·  %3")
                    .arg(modelData.weekday)
                    .arg(modelData.time)
                    .arg(modelData.enabled ? qsTr("启用") : qsTr("停用"))
            }
        }
    }
}
