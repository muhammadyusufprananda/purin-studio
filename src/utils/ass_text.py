import re


def clean_ass_text(text: str) -> str:

    text = re.sub(
        r"\{.*?\}",
        "",
        text
    )

    text = text.replace(
        r"\N",
        "\n"
    )

    return text.strip()