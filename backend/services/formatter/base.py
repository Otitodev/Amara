from abc import ABC, abstractmethod

SCRIPT_MODES = {"faithful", "audiobook"}


class BaseScriptFormatter(ABC):
    @abstractmethod
    def format_script(self, text: str, mode: str) -> str:
        pass
