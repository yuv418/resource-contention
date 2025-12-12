from src.measuresys.models import ExternalAppInstrument, Task
from src.measuresys.errors import MissingRunnableError, MissingOutdir

from dataclasses import dataclass
import os

@dataclass(kw_only=True)
class PinAppInstrument(ExternalAppInstrument):
    provider: str = 'pin'

    def compile(self):
        print(f"Compiling {os.path.abspath(self.src_dir)}")

        indir = os.path.abspath(self.src_dir)
        dir_path = os.path.dirname(os.path.realpath(__file__))


        self.pin_output_dir = os.path.join(self.bin_outdir, self.provider)
        self.pin_output_name = os.path.join(self.pin_output_dir, f"{self.app_id}")

        command = f"make PIN_OUTPUT_NAME={self.pin_output_name} PIN_INSTRUMENT_SRCFILE={indir}/{self.app_id}.cpp -C {dir_path}"
        print(f"Running {command}")

        os.makedirs(self.pin_output_dir, exist_ok=True)
        os.system(command)

        self.compiled = True

    # TODO extra_args
    def setup_task(self, metric_ids=[], extra_args=[]):
        # set up runnable
        if not self.runnable:
            raise MissingRunnableError("A runnable is not specified for this task")
        elif not self.log_outdir:
            raise MissingOutdir("An output directory is not specified for this compilable")
        else:
            self.runnable.setup_task()

            if self.runnable.task:
                self.metric_ids = metric_ids
                self.task = Task("/opt/pin/pin", ["-t", self.pin_output_name + ".so", "-o", self.outfile(), "--"] + [self.runnable.task.command] + self.runnable.task.args, 'pin', self.log_outdir, bg=self.bg)
            else:
                raise MissingRunnableError("A task is not specified within the runnable. Did you forget to call setup_task on the runnable?")
