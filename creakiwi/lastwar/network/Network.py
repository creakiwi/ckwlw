import subprocess

class Network:
    def __init__(self, apiKey: str):
        self._apiKey = apiKey

    def connected(self) -> bool:
        try:
            subprocess.check_output(['ping', '-c', '1', '-W', '1', 'last-war.creakiwi.com'])

            return True
        except subprocess.CalledProcessError:
            return False
        except Exception as e:
            print(f'Unexpected error: {e}')

            return False