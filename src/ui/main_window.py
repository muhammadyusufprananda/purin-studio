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
    QSplitter,
    QAbstractItemView
)

from PySide6.QtCore import Qt

from PySide6.QtGui import (
    QKeySequence,
    QShortcut
)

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

        self.btn_save_translation = QPushButton(
            "Simpan Terjemahan"
        )

        self.btn_commit = QPushButton(
            "Commit"
        )

        self.btn_commit_next = QPushButton(
            "Commit & Next"
        )

        self.btn_open.clicked.connect(
            self.open_ass_file
        )

        self.btn_translate.clicked.connect(
            self.translate_subtitles
        )

        self.btn_save_translation.clicked.connect(
            self.save_translation
        )

        self.btn_commit.clicked.connect(
            self.commit_current_translation
        )

        self.btn_commit_next.clicked.connect(
            self.commit_and_next
        )

        # ======================
        # Shortcut Button
        # ======================

        self.shortcut_commit_next = (
            QShortcut(
                QKeySequence(
                    "Ctrl+Return"
                ),
                self
            )
        )

        self.shortcut_commit_next.activated.connect(
            self.commit_and_next
        )

        # ======================
        # Subtitle Table
        # ======================

        self.table = QTableWidget()

        self.table.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        self.table.setColumnCount(5)

        self.table.setHorizontalHeaderLabels([
            "No",
            "Start",
            "End",
            "Original",
            "Translation"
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

        self.table.horizontalHeader().setSectionResizeMode(
            4,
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
        self.shortcut_hint = QLabel("Tip: Ctrl+Enter = Commit & Next")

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
            self.shortcut_hint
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
            self.btn_save_translation
        )

        layout.addWidget(
            self.btn_commit
        )

        layout.addWidget(
            self.btn_commit_next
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
                self.create_readonly_item(
                    dialogue.index
                )
            )

            self.table.setItem(
                row,
                1,
                self.create_readonly_item(
                    dialogue.start
                )
            )

            self.table.setItem(
                row,
                2,
                self.create_readonly_item(
                    dialogue.end
                )
            )

            self.table.setItem(
                row,
                3,
                self.create_readonly_item(
                    dialogue.clean_text
                )
            )

            self.table.setItem(
                row,
                4,
                self.create_readonly_item(
                    dialogue.translation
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

        self.populate_table(
            self.dialogues
        )

        self.on_row_selected()


    def save_translation(self):

        row = self.table.currentRow()

        if row < 0:
            return

        dialogue = self.dialogues[row]

        dialogue.translation = (
            self.translation_text.toPlainText()
        )

        self.populate_table(
            self.dialogues
        )

        self.table.selectRow(row)

        self.log.append(
            f"Saved File: {self.current_file}"
        )
    

    def create_readonly_item(
        self,
        text
    ):

        item = QTableWidgetItem(
            str(text)
        )

        item.setFlags(
            item.flags() & ~Qt.ItemIsEditable
        )

        return item
    
   
    def commit_current_translation(self):

        row = self.table.currentRow()

        if row < 0:
            return

        translation = (
            self.translation_text.toPlainText()
        )

        dialogue = self.dialogues[row]

        dialogue.translation = translation

        item = self.table.item(
            row,
            4
        )

        if item:
            item.setText(
                translation
            )

        self.log.append(
            f"Committed line #{row + 1}"
        )
    

    def commit_and_next(self):

        row = self.table.currentRow()

        if row < 0:
            return

        self.commit_current_translation()

        next_row = row + 1

        if next_row >= len(
            self.dialogues
        ):
            return

        self.table.selectRow(
            next_row
        )

        self.translation_text.setFocus()