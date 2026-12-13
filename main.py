import sys
from pathlib import Path

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class DiceApp(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Dice Rolling Distribution")
        self.resize(1100, 650)

        central_widget = QWidget(self)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(20)

        controls_panel = self._build_controls_panel()
        chart_panel = self._build_chart_panel()
        main_layout.addWidget(controls_panel)
        main_layout.addWidget(chart_panel, stretch=1)

        self.setCentralWidget(central_widget)

    def _build_controls_panel(self) -> QWidget:
        panel = QWidget(self)
        panel.setObjectName("controlPanel")
        panel.setMinimumWidth(280)
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)

        game_mode_label = QLabel("Game Mode")
        self.game_mode_combo = QComboBox()
        self.game_mode_combo.setObjectName("gameModeComboBox")
        self.game_mode_combo.addItems(
            [
                "Backgammon (2d6)",
                "Catan (2d6)",
                "D&D Stats (4d6 drop lowest)",
                "Custom (2 Dice)",
            ]
        )
        self.game_mode_combo.currentIndexChanged.connect(self.on_game_change)
        layout.addWidget(game_mode_label)
        layout.addWidget(self.game_mode_combo)

        custom_dice_group = QGroupBox("Custom Dice")
        custom_dice_group.setObjectName("customDiceGroup")
        custom_dice_form = QFormLayout(custom_dice_group)
        die_options = ["d4", "d6", "d8", "d10", "d12", "d20"]

        self.die_1_combo = QComboBox()
        self.die_1_combo.setObjectName("die1ComboBox")
        self.die_1_combo.addItems(die_options)
        self.die_2_combo = QComboBox()
        self.die_2_combo.setObjectName("die2ComboBox")
        self.die_2_combo.addItems(die_options)
        custom_dice_form.addRow("Die 1", self.die_1_combo)
        custom_dice_form.addRow("Die 2", self.die_2_combo)
        layout.addWidget(custom_dice_group)

        self.throw_button = QPushButton("Throw the Dice")
        self.throw_button.setObjectName("throwDiceButton")
        self.throw_button.clicked.connect(self.throw_dice)
        layout.addWidget(self.throw_button)

        self.start_over_button = QPushButton("Start Over")
        self.start_over_button.setObjectName("startOverButton")
        self.start_over_button.clicked.connect(self.start_over)
        layout.addWidget(self.start_over_button)

        dice_display = QHBoxLayout()
        dice_display.setSpacing(8)
        self.dice_placeholders = []
        for index in range(4):
            placeholder = QLabel(f"Die {index + 1}")
            placeholder.setObjectName("diceImagePlaceholder")
            placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder.setFixedSize(64, 64)
            placeholder.setVisible(index < 2)
            self.dice_placeholders.append(placeholder)
            dice_display.addWidget(placeholder)
        layout.addLayout(dice_display)

        layout.addStretch()

        about_button = QPushButton("About Me")
        about_button.setObjectName("aboutMeButton")
        about_button.clicked.connect(self.open_about_me)
        layout.addWidget(about_button)
        return panel

    def _build_chart_panel(self) -> QWidget:
        panel = QWidget(self)
        panel.setObjectName("chartPanel")
        layout = QVBoxLayout(panel)

        self.figure = Figure()
        self.axes = self.figure.add_subplot(111)
        self.axes.set_title("Dice Sum Distribution")
        self.axes.set_xlabel("Sum of Dice")
        self.axes.set_ylabel("Frequency")

        self.chart_canvas = FigureCanvasQTAgg(self.figure)
        layout.addWidget(self.chart_canvas)
        return panel

    def on_game_change(self, index: int) -> None:
        pass  # TODO: Update the visible dice placeholders for the selected mode.

    def throw_dice(self) -> None:
        pass  # TODO: Add dice rolling and distribution updates.

    def start_over(self) -> None:
        pass  # TODO: Reset the game state and chart.

    def crop_dice_image(self, image_path: Path) -> None:
        pass  # TODO: Add dice image cropping when image assets are available.

    def open_about_me(self) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle("About Me")
        dialog.setObjectName("aboutDialog")

        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel("Name: [Your Name]"))
        layout.addWidget(QLabel("Course: [Your Course]"))
        layout.addWidget(QLabel("Project: Dice Rolling Distribution"))

        close_button = QPushButton("Close")
        close_button.setObjectName("aboutCloseButton")
        close_button.clicked.connect(dialog.accept)
        layout.addWidget(close_button)
        dialog.exec()


def main() -> int:
    app = QApplication(sys.argv)
    stylesheet_path = Path(__file__).with_name("style.qss")
    app.setStyleSheet(stylesheet_path.read_text(encoding="utf-8"))

    window = DiceApp()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
