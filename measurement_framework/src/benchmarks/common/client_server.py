from src.measuresys.models import App, Task
from src.measuresys.errors import MissingRunnableError

from dataclasses import dataclass
import os

# Expect output in self.app_bin_outdir/app_id/client and self.app_bin_outdir/app_id/server
@dataclass(kw_only=True)
class ClientServerApp(App):
    # False if client, true if server
    is_server: bool = False
    provider: str = 'client_server_compiler'

    # set server
    def server(self):
        self.is_server = True

        return self

    def setup_task(self, metric_ids=[], extra_args=[]):
        # set up runnable
        self.binary_name = "client"
        if self.is_server:
            self.binary_name = "server"

        binary_path = os.path.join(self.app_bin_outdir, self.binary_name)
        # TODO: how to specify arguments?
        self.task = Task(binary_path, [] + extra_args, f"{self.app_id}_{self.binary_name}", self.log_outdir, self.bg)
