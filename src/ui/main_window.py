from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QPushButton,
    QTextEdit,
    QFileDialog,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QLabel,
    QSplitter
)

from PySide6.QtCore import Qt

from ass.parser import AssParser

from services.translator_service import (
    TranslatorService
)


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        # ======================
        # Window
        # ======================

        self.setWindowTitle("Purin Studio")
        self.resize(1000, 700)

        # ======================
        # State
        # ======================

        self.dialogues = []
        self.current_file = None

        # ======================
        # Central Widget
        # ======================

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout()

        # ======================
        # Open Button
        # ======================

        self.btn_open = QPushButton(
            "Pilih File .ass"
        )

        self.btn_translate = QPushButton(
            "Terjemahkan"
        )

        self.btn_open.clicked.connect(
            self.open_ass_file
        )

        self.btn_translate.clicked.connect(
            self.translate_subtitles
        )

        # ======================
        # Subtitle Table
        # ======================

        self.table = QTableWidget()

        self.table.setColumnCount(4)

        self.table.setHorizontalHeaderLabels([
            "No",
            "Start",
            "End",
            "Text"
        ])

        self.table.verticalHeader().setVisible(False)

        self.table.itemSelectionChanged.connect(
            self.on_row_selected
        )

        self.table.horizontalHeader().setSectionResizeMode(
            0,
            QHeaderView.ResizeToContents
        )

        self.table.horizontalHeader().setSectionResizeMode(
            1,
            QHeaderView.ResizeToContents
        )

        self.table.horizontalHeader().setSectionResizeMode(
            2,
            QHeaderView.ResizeToContents
        )

        self.table.horizontalHeader().setSectionResizeMode(
            3,
            QHeaderView.Stretch
        )

        # ======================
        # Log Panel
        # ======================

        self.log = QTextEdit()

        self.log.setReadOnly(True)

        # ======================
        # Detail Panel
        # ======================

        self.original_text = QTextEdit()
        self.original_text.setReadOnly(True)

        self.translation_text = QTextEdit()

        self.style_label = QLabel("-")
        self.character_label = QLabel("-")

        # ======================
        # Layout
        # ======================

        detail_widget = QWidget()

        detail_layout = QVBoxLayout()

        detail_layout.addWidget(
            QLabel("Original Text")
        )

        detail_layout.addWidget(
            self.original_text
        )

        detail_layout.addWidget(
            QLabel("Translation")
        )

        detail_layout.addWidget(
            self.translation_text
        )

        detail_layout.addWidget(
            QLabel("Style")
        )

        detail_layout.addWidget(
            self.style_label
        )

        detail_layout.addWidget(
            QLabel("Character")
        )

        detail_layout.addWidget(
            self.character_label
        )

        detail_widget.setLayout(
            detail_layout
        )

        splitter = QSplitter(
            Qt.Horizontal
        )

        splitter.addWidget(
            self.table
        )

        splitter.addWidget(
            detail_widget
        )

        splitter.setSizes([
            700,
            300
        ])

        layout.addWidget(
            self.btn_open
        )

        layout.addWidget(
            self.btn_translate
        )

        layout.addWidget(
            splitter
        )

        layout.addWidget(
            self.log
        )

        central.setLayout(layout)

    def open_ass_file(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Pilih File ASS",
            "",
            "ASS Files (*.ass)"
        )

        if not file_path:
            return

        self.current_file = file_path

        parser = AssParser(file_path)

        result = parser.parse()

        self.dialogues = parser.extract_dialogues()

        self.populate_table(
            self.dialogues
        )

        self.update_log(
            result,
            self.dialogues
        )

    def populate_table(self, dialogues):

        self.table.setRowCount(
            len(dialogues)
        )

        for row, dialogue in enumerate(dialogues):

            self.table.setItem(
                row,
                0,
                QTableWidgetItem(
                    str(dialogue.index)
                )
            )

            self.table.setItem(
                row,
                1,
                QTableWidgetItem(
                    dialogue.start
                )
            )

            self.table.setItem(
                row,
                2,
                QTableWidgetItem(
                    dialogue.end
                )
            )

            self.table.setItem(
                row,
                3,
                QTableWidgetItem(
                    dialogue.clean_text
                )
            )

    def update_log(
        self,
        result,
        dialogues
    ):

        self.log.clear()

        self.log.append(
            f"File      : {result['file_name']}"
        )

        self.log.append(
            f"Lines     : {result['total_lines']}"
        )

        self.log.append(
            f"Dialogue  : {result['dialogues']}"
        )

        self.log.append(
            f"Comment   : {result['comments']}"
        )

        self.log.append(
            f"Style     : {result['styles']}"
        )

        self.log.append("")

        self.log.append(
            "=== SAMPLE DIALOGUE ==="
        )

        self.log.append("")

        for dialogue in dialogues[:5]:

            self.log.append(
                dialogue.clean_text
            )
    
    def on_row_selected(self):

        row = self.table.currentRow()

        if row < 0:
            return

        if row >= len(self.dialogues):
            return

        dialogue = self.dialogues[row]

        self.original_text.setPlainText(
            dialogue.clean_text
        )

        self.translation_text.setPlainText(
            dialogue.translation
        )

        self.style_label.setText(
            dialogue.style
        )

        self.character_label.setText(
            dialogue.character
        )
    
    def translate_subtitles(self):

        if not self.dialogues:
            return

        translator = TranslatorService()

        texts = []

        for dialogue in self.dialogues:

            texts.append(
                dialogue.clean_text
            )

        translations = translator.translate(
            texts
        )

        for dialogue, translation in zip(
            self.dialogues,
            translations
        ):
            dialogue.translation = translation

        self.log.append("")
        self.log.append(
            f"Translated {len(translations)} subtitles"
        )

        self.on_row_selected()