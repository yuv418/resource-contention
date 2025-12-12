from src.external_app_instruments.pin import PinAppInstrument
from src.benchmarks.common.client_server import ClientServerApp
from src.measuresys.models import Measurement

from dataclasses import dataclass, field

import os

@dataclass(kw_only=True)
class AppClass(ClientServerApp):
    app_id: str = 'send_30_bytes'
    name: str = 'Send 30 bytes benchmark'
    description: str = 'Server listens on port 17652 UDP, client sends 30 bytes 10 times in a loop'
    exposed_measurements: list[Measurement] = field(default_factory=lambda: [])
    src_dir: str = os.path.dirname(os.path.realpath(__file__))
