# filename: gui/sidebar.py
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QSpinBox, QDoubleSpinBox, QGroupBox,
                              QProgressBar, QFormLayout, QComboBox, QScrollArea)
from PyQt6.QtCore import Qt
import config


class Sidebar(QWidget):
    def __init__(self, on_start, on_stop, on_instruction):
        super().__init__()
        self.setFixedWidth(310)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(5, 5, 5, 5)
        main_layout.setSpacing(5)

        # Контейнер прокрутки для размещения всех элементов настроек
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 5, 0)
        scroll_layout.setSpacing(8)

        # Сборка блоков параметров
        scroll_layout.addWidget(self._build_session(on_start, on_stop))
        scroll_layout.addWidget(self._build_angle_thresholds())
        scroll_layout.addWidget(self._build_knee_thresholds())
        scroll_layout.addWidget(self._build_stability_settings())
        scroll_layout.addWidget(self._build_live())

        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)

        btn_instr = QPushButton("📋  КАК ПРАВИЛЬНО СТОЯТЬ")
        btn_instr.clicked.connect(on_instruction)
        main_layout.addWidget(btn_instr)

    def _build_session(self, on_start, on_stop) -> QGroupBox:
        g = QGroupBox("Настройки сессии")
        l = QVBoxLayout(g)
        
        self.combo_orient = QComboBox()
        self.combo_orient.addItems(["Сбоку (90°)", "Спереди (0°)"])
        
        self.spin_target = QSpinBox()
        self.spin_target.setRange(1, 200)
        self.spin_target.setValue(10)

        self.spin_calib_time = QSpinBox()
        self.spin_calib_time.setRange(2, 20)
        self.spin_calib_time.setValue(7)
        self.spin_calib_time.setSuffix(" сек")
        
        self.btn_start = QPushButton("▶  СТАРТ")
        self.btn_stop  = QPushButton("■  СТОП")
        self.btn_stop.setObjectName("StopBtn")
        self.btn_stop.setEnabled(False)
        self.btn_start.clicked.connect(on_start)
        self.btn_stop.clicked.connect(on_stop)
        
        row = QHBoxLayout()
        row.addWidget(self.btn_start)
        row.addWidget(self.btn_stop)
        
        self.progress = QProgressBar()
        self.progress.setFormat("%v / %m повторов")
        
        l.addWidget(QLabel("Ракурс съемки:"))
        l.addWidget(self.combo_orient)
        l.addWidget(QLabel("Целевых повторов:"))
        l.addWidget(self.spin_target)
        l.addWidget(QLabel("Время калибровки:"))
        l.addWidget(self.spin_calib_time)
        l.addLayout(row)
        l.addWidget(self.progress)
        return g

    def _build_angle_thresholds(self) -> QGroupBox:
        g = QGroupBox("Углы (спина и сед)")
        f = QFormLayout(g)
        self.spin_depth = self._spin(
            config.SQUAT_DEPTH_MIN, config.SQUAT_DEPTH_MAX, config.SQUAT_DEPTH)
        self.spin_reset = self._spin(
            config.RESET_ANGLE_MIN, config.RESET_ANGLE_MAX, config.RESET_ANGLE)
        self.spin_warn  = self._spin(
            config.WARN_OFFSET_MIN, config.WARN_OFFSET_MAX, config.WARN_OFFSET)
        self.spin_bad   = self._spin(
            config.BAD_OFFSET_MIN, config.BAD_OFFSET_MAX, config.BAD_OFFSET)
        
        f.addRow("Глубина приседа (°):", self.spin_depth)
        f.addRow("Угол выпрямления (°):", self.spin_reset)
        f.addRow("Наклон — пред. (°):", self.spin_warn)
        f.addRow("Наклон — ошибка (°):", self.spin_bad)
        return g

    def _build_knee_thresholds(self) -> QGroupBox:
        g = QGroupBox("Контроль коленей")
        f = QFormLayout(g)

        self.double_spin_knee_warn = self._double_spin(0.30, 1.20, config.KNEE_TOE_RATIO_WARN)
        self.double_spin_knee_bad  = self._double_spin(0.40, 1.50, config.KNEE_TOE_RATIO_BAD)
        
        self.double_spin_valgus_warn = self._double_spin(0.50, 1.00, config.VALGUS_WARN_RATIO)
        self.double_spin_valgus_bad  = self._double_spin(0.40, 0.95, config.VALGUS_BAD_RATIO)

        f.addRow("Вынос колена — пред. (коэф):", self.double_spin_knee_warn)
        f.addRow("Вынос колена — ош. (коэф):", self.double_spin_knee_bad)
        f.addRow("Вальгус — пред. (коэф):", self.double_spin_valgus_warn)
        f.addRow("Вальгус — ош. (коэф):", self.double_spin_valgus_bad)
        return g

    def _build_stability_settings(self) -> QGroupBox:
        g = QGroupBox("Антидребезг фильтры")
        f = QFormLayout(g)

        self.spin_debounce = self._spin(1, 10, config.ERROR_DEBOUNCE_FRAMES)
        self.spin_fsm_debounce = self._spin(1, 5, config.DEBOUNCE_FRAMES)

        f.addRow("Задержка ошибок (кадров):", self.spin_debounce)
        f.addRow("Задержка фаз FSM (кадров):", self.spin_fsm_debounce)
        return g

    def _build_live(self) -> QGroupBox:
        g = QGroupBox("Текущие показатели")
        l = QVBoxLayout(g)
        self.lbl_reps = QLabel("0")
        self.lbl_reps.setObjectName("StatsLabel")
        self.lbl_reps.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_feedback = QLabel("ОЖИДАНИЕ")
        self.lbl_feedback.setAlignment(Qt.AlignmentFlag.AlignCenter)
        l.addWidget(QLabel("Выполнено повторов:"))
        l.addWidget(self.lbl_reps)
        l.addWidget(QLabel("Подсказка:"))
        l.addWidget(self.lbl_feedback)
        return g

    @staticmethod
    def _spin(mn: int, mx: int, val: int) -> QSpinBox:
        s = QSpinBox()
        s.setRange(mn, mx)
        s.setValue(val)
        return s

    @staticmethod
    def _double_spin(mn: float, mx: float, val: float) -> QDoubleSpinBox:
        s = QDoubleSpinBox()
        s.setRange(mn, mx)
        s.setValue(val)
        s.setSingleStep(0.05)
        s.setDecimals(2)
        return s
