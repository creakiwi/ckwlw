from creakiwi.lastwar.game.Task import Task
from datetime import datetime

import requests

class HttpClient:
    def __init__(self, endpoint: str, api_key: str|None = None):
        self._endpoint = endpoint
        self._api_key = api_key

    @staticmethod
    def _serialize(object: object):
        return  {
            k: (v.isoformat(timespec="seconds") if isinstance(v, datetime) else v)
            for k, v in object.__dict__.items()
        }

    def post_task(self, task: Task):
        if (
                task.x is None
                or task.y is None
                or task.server is None
        ):
            return False
        try:
            response = requests.post(f"{self._endpoint}/api/tasks/{self._api_key}", json=self._serialize(task))
            print(response.status_code)
            print(response.json())
        except Exception as e:
            print(e)

        return True

    def get_tasks_to_update(self, server: int) -> [dict]:
        tasks = []
        try:
            response = requests.get(f"{self._endpoint}/api/tasks/{self._api_key}/{server}")
            if response.status_code == 200:
                tasks = response.json()
        except Exception as e:
            print(e)
        finally:
            return tasks
