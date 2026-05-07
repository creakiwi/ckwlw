import os
import sys
from creakiwi.lastwar import CkwLw

if __name__ == '__main__':
    os.environ["DISPLAY"] = ":0"

    ckwlw = CkwLw()
    ckwlw.mainloop()
    try:
        pass
    except Exception as exception:
        print(f'[KO] {exception}')
        sys.exit(1)
