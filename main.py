import sys
from pathlib import Path

import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from About_me import AboutWindow

class DiceApp(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Dice Rolling Distribution")
        self.resize(1100, 650)
        self.total_rolls = 0
        self.sum_history: list[int] = []
        self.doubles_count = 0
        self.d6_pixmaps = self._load_dice_images()
        self.stacked_widget = QStackedWidget(self)
        self.setCentralWidget(self.stacked_widget)
        self.welcome_screen = self._build_welcome_screen()
        self.game_screen = self._build_game_screen()
        self.stacked_widget.addWidget(self.welcome_screen)
        self.stacked_widget.addWidget(self.game_screen)
        self.stacked_widget.setCurrentIndex(0)

    def _build_welcome_screen(self) -> QWidget:
        screen = QWidget(self)
        screen.setObjectName("welcomeScreen")
        outer_layout = QVBoxLayout(screen)
        outer_layout.addStretch()

        card = QWidget(screen)
        card.setObjectName("welcomeCard")
        card.setMaximumWidth(420)
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(12)

        title = QLabel("Dice Rolling Distribution")
        title.setObjectName("welcomeTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle = QLabel("Select a game to begin:")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(title)
        card_layout.addWidget(subtitle)

        games = [
            ("Dungeons & Dragons (4d6 drop lowest)", "D&D Stats (4d6 drop lowest)"),
            ("Catan (2d6)", "Catan (2d6)"),
            ("Shesh Besh (2d6)", "Shesh Besh (2d6)"),
            ("Basic (2 Dice)", "Basic (2 Dice)"),
            ("test (Custom 2 Dice)", "test"),
        ]

        for button_text, mode_name in games:
            btn = QPushButton(button_text)
            btn.setObjectName("gameSelectButton")
            btn.setMinimumHeight(40)
            btn.clicked.connect(lambda _checked=False, m=mode_name: self.select_game(m))
            card_layout.addWidget(btn)

        card_layout.addSpacing(10)
        about_btn = QPushButton("About Me")
        about_btn.setObjectName("aboutMeButton")
        about_btn.clicked.connect(self.open_about_me)
        card_layout.addWidget(about_btn)

        row_layout = QHBoxLayout()
        row_layout.addStretch()
        row_layout.addWidget(card)
        row_layout.addStretch()

        outer_layout.addLayout(row_layout)
        outer_layout.addStretch()
        return screen
    
    def _build_game_screen(self) -> QWidget:
        screen = QWidget(self)
        main_layout = QHBoxLayout(screen)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(20)

        controls_panel = self._build_controls_panel()
        chart_panel = self._build_chart_panel()
        main_layout.addWidget(controls_panel)
        main_layout.addWidget(chart_panel, stretch=1)
        return screen
    
    def _build_controls_panel(self) -> QWidget:
        
        panel = QWidget(self)
        panel.setObjectName("controlPanel")
        panel.setMinimumWidth(280)
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)

        back_button = QPushButton("← Back to Games")
        back_button.setObjectName("backButton")
        back_button.clicked.connect(self.go_back_to_menu)
        layout.addWidget(back_button)

        game_mode_label = QLabel("Game Mode")
        self.game_mode_combo = QComboBox()
        self.game_mode_combo.setObjectName("gameModeComboBox")
        self.game_mode_combo.addItems(
            [
                "Shesh Besh (2d6)",
                "Catan (2d6)",
                "D&D Stats (4d6 drop lowest)",
                "Basic (2 Dice)",
                "test",
            ]
        )
        
        self.game_mode_combo.currentIndexChanged.connect(self.on_game_change)
        layout.addWidget(game_mode_label)
        layout.addWidget(self.game_mode_combo)

        self.custom_dice_group = QGroupBox("Custom Dice")
        self.custom_dice_group.setObjectName("customDiceGroup")
        custom_dice_form = QFormLayout(self.custom_dice_group)
        die_options = ["d4", "d6", "d8", "d10", "d12", "d20"]

        self.die_1_combo = QComboBox()
        self.die_1_combo.setObjectName("die1ComboBox")
        self.die_1_combo.addItems(die_options)
        self.die_1_combo.setCurrentText("d6")
        self.die_1_combo.currentIndexChanged.connect(self.on_custom_dice_change)

        self.die_2_combo = QComboBox()
        self.die_2_combo.setObjectName("die2ComboBox")
        self.die_2_combo.addItems(die_options)
        self.die_2_combo.setCurrentText("d6")
        self.die_2_combo.currentIndexChanged.connect(self.on_custom_dice_change)

        custom_dice_form.addRow("Die 1", self.die_1_combo)
        custom_dice_form.addRow("Die 2", self.die_2_combo)
        layout.addWidget(self.custom_dice_group)
        self.custom_dice_group.setVisible(False)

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
        self._init_empty_chart()
        self.chart_canvas = FigureCanvasQTAgg(self.figure)
        layout.addWidget(self.chart_canvas)
        return panel
    
    def _init_empty_chart(self) -> None:
        self.axes.clear()
        self.axes.set_title("Dice Sum Distribution")
        self.axes.set_xlabel("Sum of Dice")
        self.axes.set_ylabel("Frequency")

    def _get_custom_sides(self) -> tuple[int, int]:
        s1 = int(self.die_1_combo.currentText()[1:])
        s2 = int(self.die_2_combo.currentText()[1:])
        return s1, s2
    
    def select_game(self, mode_name: str) -> None:
        index = self.game_mode_combo.findText(mode_name)
        if index != -1:
            self.game_mode_combo.setCurrentIndex(index)
        self.on_game_change(self.game_mode_combo.currentIndex())
        self.stacked_widget.setCurrentIndex(1)

    def go_back_to_menu(self) -> None:
        self.stacked_widget.setCurrentIndex(0)

    def on_game_change(self, _index: int) -> None:
        mode = self.game_mode_combo.currentText()
        is_dnd = mode.startswith("D&D")
        is_test = mode == "test"
        is_basic = mode.startswith("Basic")
        num_dice = 4 if is_dnd else 2
        for i, placeholder in enumerate(self.dice_placeholders):
            placeholder.setVisible(i < num_dice)

        self.custom_dice_group.setVisible(is_test)
        self.custom_dice_group.setEnabled(is_test)
        if not is_test:
            self.die_1_combo.blockSignals(True)
            self.die_2_combo.blockSignals(True)
            self.die_1_combo.setCurrentText("d6")
            self.die_2_combo.setCurrentText("d6")
            self.die_1_combo.blockSignals(False)
            self.die_2_combo.blockSignals(False)
        
        self.start_over()

    def on_custom_dice_change(self, _index: int) -> None:
        if self.game_mode_combo.currentText() == "test":
            self.start_over()

    def _load_dice_images(self) -> dict[int, QPixmap]:
        pixmaps: dict[int, QPixmap] = {}
        base_dir = Path(__file__).parent
        for face in range(1, 7):
            img_path = base_dir / f"Dice-{face}.png"
            if not img_path.exists():
                img_path = base_dir / "images" / f"Dice-{face}.png"
            if img_path.exists():
                pixmaps[face] = QPixmap(str(img_path)).scaled(
                    56,
                    56,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
        return pixmaps

    def _set_die_display(self, index: int, sides: int, value: int, dropped: bool = False) -> None:
        placeholder = self.dice_placeholders[index]
        placeholder.setStyleSheet("border: 2px solid crimson;" if dropped else "")
        if sides == 6 and value in self.d6_pixmaps:
            placeholder.setPixmap(self.d6_pixmaps[value])
        else:
            placeholder.clear()
            placeholder.setText(f"{value}\n(drop)" if dropped else str(value))
    
    def throw_dice(self) -> None:
        mode = self.game_mode_combo.currentText()
        self.total_rolls += 1

        if mode.startswith("D&D"):
            rolls = np.random.randint(1, 7, size=4)
            lowest_idx = int(np.argmin(rolls))
            stat_sum = int(np.sum(rolls) - rolls[lowest_idx])
            self.sum_history.append(stat_sum)
            for i, val in enumerate(rolls):
                self._set_die_display(i, 6, int(val), dropped=(i == lowest_idx))
        elif mode.startswith("Shesh Besh"):
            rolls = np.random.randint(1, 7, size=2)
            if rolls[0] == rolls[1]:
                self.doubles_count += 1
            self.sum_history.append(int(np.sum(rolls)))
            for i, val in enumerate(rolls):
                self._set_die_display(i, 6, int(val))

        elif mode.startswith("Catan"):
            rolls = np.random.randint(1, 7, size=2)
            self.sum_history.append(int(np.sum(rolls)))
            for i, val in enumerate(rolls):
                self._set_die_display(i, 6, int(val))

        elif mode == "test":
            s1, s2 = self._get_custom_sides()
            r1 = int(np.random.randint(1, s1 + 1))
            r2 = int(np.random.randint(1, s2 + 1))
            self.sum_history.append(r1 + r2)
            self._set_die_display(0, s1, r1)
            self._set_die_display(1, s2, r2)
        
        else:  # Basic (2 Dice)
            rolls = np.random.randint(1, 7, size=2)
            self.sum_history.append(int(np.sum(rolls)))
            for i, val in enumerate(rolls):
                self._set_die_display(i, 6, int(val))
        
        self._update_chart()
    
    def _update_chart(self) -> None:
        mode = self.game_mode_combo.currentText()
        self.axes.clear()
        if mode.startswith("Catan"):
            bins = np.arange(2, 13)
            counts = [self.sum_history.count(x) for x in bins]
            colors = ["crimson" if x == 7 else "royalblue" for x in bins]
            self.axes.bar(bins, counts, color=colors, edgecolor="black", linewidth=0.5)
            prob_7 = (counts[5] / self.total_rolls) * 100
            self.axes.set_title(
                f"Catan (2d6) — Robber (7) Chance: {prob_7:.1f}% ({counts[5]}/{self.total_rolls})"
            )
            self.axes.set_xlabel("Sum of Dice (7 = Robber)")
            self.axes.set_ylabel("Frequency")
            self.axes.set_xticks(bins)
        elif mode.startswith("Shesh Besh"):
            regular = self.total_rolls - self.doubles_count
            categories = ["Regular (2 moves)", "Double! (4 moves)"]
            counts = [regular, self.doubles_count]
            bars = self.axes.bar(
                categories, counts, color=["steelblue", "darkorange"], edgecolor="black", linewidth=0.5
            )
            double_pct = (self.doubles_count / self.total_rolls) * 100
            for bar, count in zip(bars, counts):
                pct = (count / self.total_rolls) * 100
                self.axes.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height(),
                    f"{count} ({pct:.1f}%)",
                    ha="center",
                    va="bottom",
                )
            self.axes.set_title(
                f"Shesh Besh — Double Chance: {double_pct:.1f}% (Rolls: {self.total_rolls})"
            )
            self.axes.set_ylabel("Frequency")
            self.axes.set_ylim(0, max(counts) * 1.2 + 1)
        elif mode.startswith("D&D"):
            bins = np.arange(3, 19)
            counts = [self.sum_history.count(x) for x in bins]
            avg_stat = np.mean(self.sum_history)
            self.axes.bar(bins, counts, color="seagreen", edgecolor="black", linewidth=0.5)
            self.axes.set_title(
                f"D&D 4d6 Drop Lowest — Avg Stat: {avg_stat:.2f} (Rolls: {self.total_rolls})"
            )
            self.axes.set_xlabel("Stat Total (3–18)")
            self.axes.set_ylabel("Frequency")
            self.axes.set_xticks(bins)
        elif mode == "test":
            s1, s2 = self._get_custom_sides()
            bins = np.arange(2, s1 + s2 + 1)
            counts = [self.sum_history.count(x) for x in bins]
            self.axes.bar(bins, counts, color="royalblue", edgecolor="black", linewidth=0.5)
            self.axes.set_title(f"Test Mode (d{s1} + d{s2}, Rolls: {self.total_rolls})")
            self.axes.set_xlabel("Sum of Dice")
            self.axes.set_ylabel("Frequency")
            if len(bins) <= 20:
                self.axes.set_xticks(bins)

        else:
            bins = np.arange(2, 13)
            counts = [self.sum_history.count(x) for x in bins]
            self.axes.bar(bins, counts, color="royalblue", edgecolor="black", linewidth=0.5)
            self.axes.set_title(f"Basic (2d6, Rolls: {self.total_rolls})")
            self.axes.set_xlabel("Sum of Dice")
            self.axes.set_ylabel("Frequency")
            self.axes.set_xticks(bins)
        self.chart_canvas.draw()

    def start_over(self) -> None:
        self.total_rolls = 0
        self.sum_history.clear()
        self.doubles_count = 0
        for i, placeholder in enumerate(self.dice_placeholders):
            placeholder.clear()
            placeholder.setStyleSheet("")
            placeholder.setText(f"Die {i + 1}")
        self._init_empty_chart()
        self.chart_canvas.draw()

    def open_about_me(self) -> None:
        self.about_window = AboutWindow()
        self.about_window.show()

def main() -> int:
    app = QApplication(sys.argv)
    stylesheet_path = Path(__file__).with_name("style.qss")
    app.setStyleSheet(stylesheet_path.read_text(encoding="utf-8"))

    window = DiceApp()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
