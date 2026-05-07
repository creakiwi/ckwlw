import os
import platform
from creakiwi import CreakiwiException
from .Display import Display
from .DisplayOSX import DisplayOSX
from .DisplayWayland import DisplayWayland
from .DisplayWindows import DisplayWindows
from .DisplayX11 import DisplayX11

class DisplayBuilder:
    @staticmethod
    def display():
        system: str = platform.system()
        match system:
            case 'Darwin':
                return DisplayOSX()
            case 'Windows':
                return DisplayWindows()
            case 'Linux':
                if 'WAYLAND_DISPLAY' in os.environ:
                    return DisplayWayland()
                elif 'DISPLAY' in os.environ:
                    return DisplayX11()
                else:
                    raise CreakiwiException('Unsupported display on Linux')
            case _:
                raise CreakiwiException(f'Unsupported display on {system}')

__all__ = [
    'Display',
    'DisplayBuilder',
    'DisplayOSX',
    'DisplayWayland',
    'DisplayWindows',
    'DisplayX11',
]

"""
class Screen(ABC):
    def __init__(self):
        self.platform = sys.platform
        if False == self.supports(self.platform):
            raise CreakiwiException(f'Unsupported platform: {sys.platform}')

    @abstractmethod
    def supports(self, platform: str) -> bool:
        pass

    def __str__(self) -> str:
        return self.platform

    def size(self) -> pyautogui.Size:
        return pyautogui.size()

class LinuxScreen(Screen):
    def supports(self, platform) -> bool:
        return platform.__eq__('linux')

class WindowsScreen(Screen):
    def supports(self, platform: str) -> bool:
        return platform.__eq__('win32')

class MacOSScreen(Screen):
    def supports(self, platform: str) -> bool:
        return platform.__eq__('darwin')

def screenBuilder() -> Screen:
    match sys.platform:
        case 'linux':
            return LinuxScreen()
        case 'darwin':
            return MacOSScreen()
        case 'win32':
            return WindowsScreen()
        case _:
            raise CreakiwiException(f'Unsupported platform: {sys.platform}')
"""