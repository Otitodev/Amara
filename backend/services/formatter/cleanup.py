import re


class CleanupScriptFormatter:
    def format_script(self, text: str, mode: str) -> str:
        cleaned = normalize_text(text)
        if mode == "audiobook":
            return adapt_for_listening(cleaned)
        return cleaned


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\u00a0", " ", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    cleaned_lines: list[str] = []
    previous = ""
    for raw_line in text.split("\n"):
        line = raw_line.strip()
        if not line:
            if cleaned_lines and cleaned_lines[-1] != "":
                cleaned_lines.append("")
            continue

        if is_page_artifact(line) or line == previous:
            continue

        line = line.replace("|", " | ")
        line = re.sub(r"\s+", " ", line)
        line = strip_markdown_noise(line)
        if line:
            cleaned_lines.append(line)
            previous = line

    return "\n".join(cleaned_lines).strip()


def adapt_for_listening(text: str) -> str:
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    spoken: list[str] = []

    for paragraph in paragraphs:
        if looks_like_heading(paragraph):
            spoken.append(f"{paragraph}.")
            continue

        lines = [line.strip() for line in paragraph.split("\n") if line.strip()]
        if lines and all(is_bullet(line) for line in lines):
            bullets = [bullet_to_sentence(line) for line in lines]
            spoken.append("Key points. " + " ".join(bullets))
            continue

        if any("|" in line for line in lines):
            table_lines = [table_line_to_sentence(line) for line in lines]
            spoken.append("Table summary. " + " ".join(table_lines))
            continue

        rewritten = paragraph.replace("\n", " ")
        rewritten = re.sub(r"\s+", " ", rewritten)
        rewritten = re.sub(r"(?<!\.)\s*:\s*", ": ", rewritten)
        spoken.append(rewritten)

    script = "\n\n".join(spoken)
    script = re.sub(r"\s+([,.!?;:])", r"\1", script)
    return script.strip()


def strip_markdown_noise(line: str) -> str:
    line = re.sub(r"^#{1,6}\s*", "", line)
    line = re.sub(r"^\>\s*", "", line)
    line = re.sub(r"`{1,3}", "", line)
    line = re.sub(r"\[(.*?)\]\((.*?)\)", r"\1", line)
    line = re.sub(r"!\[(.*?)\]\((.*?)\)", r"\1", line)
    line = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
    line = re.sub(r"__(.*?)__", r"\1", line)
    line = re.sub(r"\*(.*?)\*", r"\1", line)
    line = re.sub(r"_(.*?)_", r"\1", line)
    return line.strip()


def is_page_artifact(line: str) -> bool:
    return bool(
        re.fullmatch(r"(page\s+)?\d+(\s+of\s+\d+)?", line, flags=re.IGNORECASE)
    )


def looks_like_heading(text: str) -> bool:
    if len(text) > 90:
        return False
    if text.endswith((".", "!", "?")):
        return False
    words = text.split()
    return 0 < len(words) <= 12 and text == text.title()


def is_bullet(line: str) -> bool:
    return bool(re.match(r"^([-*•]|\d+[.)])\s+", line))


def bullet_to_sentence(line: str) -> str:
    content = re.sub(r"^([-*•]|\d+[.)])\s+", "", line).strip()
    if not content.endswith((".", "!", "?")):
        content += "."
    return content


def table_line_to_sentence(line: str) -> str:
    parts = [part.strip(" -") for part in line.split("|") if part.strip(" -")]
    if not parts:
        return ""
    if len(parts) == 1:
        return bullet_to_sentence(parts[0])
    first, rest = parts[0], ", ".join(parts[1:])
    sentence = f"{first}: {rest}"
    if not sentence.endswith((".", "!", "?")):
        sentence += "."
    return sentence
