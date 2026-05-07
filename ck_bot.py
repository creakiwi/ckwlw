import pyautogui
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'creakiwi'))

from creakiwi import CreakiwiException
from creakiwi.display import screenBuilder
from abc import ABC, abstractmethod
from enum import Enum
from typing import Optional
from pyscreeze import Box, Point

class ViewEnum(Enum):
    HEADQUARTER = 'headquarter'
    WORLD = 'world'

class View(ABC):
    def __init__(self, name: ViewEnum):
        self.name = name

    def getArea(self, screenShot: str, locale: Optional[str] = None):
        screenPath = './assets/'
        if None != locale:
            screenPath += f'{locale}/'

        screenPath += f'{screenShot}.png'

        try:
            return pyautogui.locateOnScreen(screenPath)
        except pyautogui.ImageNotFoundException as exception:
            return None

    def click(self, button: Box):
        center = pyautogui.center(button)
        pyautogui.moveTo(center.x, center.y, 0.5)
        pyautogui.click(center.x, center.y)

    @abstractmethod
    def run(self):
        pass

class HeadQuarterView(View):
    def __init__(self):
        super().__init__(ViewEnum.HEADQUARTER)
        self.worldButton = self.getArea('world')

    def run(self):
        self.click(self.worldButton)

class WorldView(View):
    def __init__(self):
        super().__init__(ViewEnum.WORLD)
        self.headQuarterButton = self.getArea('headquarter')

    def run(self):
        self.click(self.headQuarterButton)

class CreakiwiBot:
    def __init__(self):
        self.currentView = None
        pyautogui.vscroll(100)

        try:
            worldButton = pyautogui.locateOnScreen('./assets/world.png')
            self.currentView = HeadQuarterView()
        except pyautogui.ImageNotFoundException as exception:
            try:
                print(f'[!!] Not in base view, try to determine if in base world') 
                baseButton = pyautogui.locateOnScreen('./assets/headquarter.png')
                self.currentView = WorldView()
            except pyautogui.ImageNotFoundException as exception:
                raise CreakiwiException(f'Could not determine current view')

    def run(self):
        self.currentView.run()

if __name__ == '__main__':
    pyautogui.sleep(3)
    bot = CreakiwiBot()
    bot.run()
    try:
        pass
        #display = screenBuilder()
        #print(display.size())
    except CreakiwiException as exception:
        print(f'[KO] {exception}')
        sys.exit(1)
