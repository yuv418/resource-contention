from src.measuresys.models import Task
from dataclasses import dataclass, field

@dataclass
class SleepTask(Task):
    # In seconds?
    sleep_time: int = 1

    def __init__(self, sleep_time=1):
        self.command = "sleep"
        self.command_name = "sleep task"
        self.sleep_time = sleep_time

        # For now
        self.outdir = '.'
        self.bg = False

        self.args = [str(self.sleep_time)]
        self.completion_tasks = []
