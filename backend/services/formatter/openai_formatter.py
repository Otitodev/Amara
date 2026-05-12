from openai import OpenAI

from config import settings


class OpenAIScriptFormatter:
    def __init__(self) -> None:
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)

    def format_script(self, text: str, mode: str) -> str:
        prompt = build_prompt(text, mode)
        response = self.client.responses.create(
            model=settings.SCRIPT_FORMATTER_MODEL,
            input=prompt,
        )
        output = getattr(response, "output_text", "") or ""
        if not output.strip():
            raise ValueError("Formatter returned empty output")
        return output.strip()


def build_prompt(text: str, mode: str) -> str:
    shared = (
        "You convert extracted document text into a script that sounds natural in text to speech. "
        "Preserve the original meaning and important details. Remove extraction noise, repeated "
        "headers, page artifacts, raw markdown syntax, and obvious formatting junk. "
        "Do not add commentary."
    )
    if mode == "faithful":
        instructions = (
            "Use faithful mode. Keep wording and structure as close to the source as "
            "possible while cleaning it up for listening. Preserve ordering, headings, "
            "and key details. Convert broken bullets or tables into clear spoken text "
            "without summarizing away content."
        )
    else:
        instructions = (
            "Use audiobook mode. Rewrite the text so it flows naturally when spoken "
            "aloud. Turn headings into brief section introductions, convert bullets "
            "and tables into smooth narration, and break dense passages into clear "
            "spoken paragraphs. Do not read markdown symbols or formatting artifacts."
        )
    return f"{shared}\n\n{instructions}\n\nDocument text:\n{text}"
