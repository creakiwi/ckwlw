import sys
import os
sys.path.append(os.path.abspath("scripts"))
from LastWarLegacy import LastWarLegacy
from GameWindow import GameWindow

class CreakiwiBot:
    def __init__(self, bot):
        self._bot = bot
        self._game_window = GameWindow(bot)
        self.iterations = 0

    def run(self):
        # We perform a basic run equivalent to `ck_bot.py` logic
        print("[Python] Starting Bot logic...")
        try:
            self._bot.wait(1.0)
            world_btn = self._bot.find_image("../assets/world.png", 0.8, None, True)
            if world_btn:
                print("[Python] In HeadQuarter view, clicking World.")
                self._bot.click(world_btn[0], world_btn[1])
            else:
                hq_btn = self._bot.find_image("../assets/headquarter.png", 0.8, None, True)
                if hq_btn:
                    print("[Python] In World view, clicking HeadQuarter.")
                    self._bot.click(hq_btn[0], hq_btn[1])
                else:
                    print("[Python] Could not determine view. Continuing.")
        except Exception as e:
            print(f"[Python] Error during view detect: {e}")
        
        # Test full legacy logic object
        lwl = LastWarLegacy(self._bot)
        # lwl.inspect_map_dumb()

if __name__ == '__main__':
    # This runs within the Rust embedded engine context, `bot` is automatically injected
    # We instantiate CreakiwiBot utilizing the globally injected 'bot' object
    cb = CreakiwiBot(bot)
    cb.run()
