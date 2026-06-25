class TranslatorService:

    def translate(self, texts):

        results = []

        for text in texts:

            results.append(
                f"[ID] {text}"
            )

        return results