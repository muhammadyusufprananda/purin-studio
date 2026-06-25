from pathlib import Path
from models.dialogue import Dialogue
from utils.ass_text import clean_ass_text

class AssParser:

    def __init__(self, file_path: str):
        self.file_path = Path(file_path)

    def parse(self):

        content = self.file_path.read_text(
            encoding="utf-8",
            errors="ignore"
        )

        lines = content.splitlines()

        dialogue_count = 0
        comment_count = 0
        style_count = 0

        for line in lines:

            if line.startswith("Dialogue:"):
                dialogue_count += 1

            elif line.startswith("Comment:"):
                comment_count += 1

            elif line.startswith("Style:"):
                style_count += 1

        return {
            "file_name": self.file_path.name,
            "total_lines": len(lines),
            "dialogues": dialogue_count,
            "comments": comment_count,
            "styles": style_count,
        }
    
    def extract_dialogues(self):

        content = self.file_path.read_text(
            encoding="utf-8",
            errors="ignore"
        )

        lines = content.splitlines()

        dialogues = []

        for line in lines:

            if not line.startswith("Dialogue:"):
                continue

            # ASS memiliki 9 field tetap
            parts = line.split(",", 9)

            if len(parts) < 10:
                continue

            raw_text = parts[9]

            dialogue = Dialogue(
                index=len(dialogues) + 1,
                layer=parts[0].replace(
                    "Dialogue:",
                    ""
                ).strip(),
                start=parts[1],
                end=parts[2],
                style=parts[3],
                character=parts[4],
                text=raw_text,
                clean_text=clean_ass_text(raw_text)
            )

            dialogues.append(dialogue)

        return dialogues