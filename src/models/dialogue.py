from dataclasses import dataclass


@dataclass
class Dialogue:

    index: int

    layer: str

    start: str

    end: str

    style: str

    character: str

    text: str

    clean_text: str = ""

    translation: str = ""

    qc_status: str = "pending"