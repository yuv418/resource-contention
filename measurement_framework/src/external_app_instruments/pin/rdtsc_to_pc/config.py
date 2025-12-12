from src.external_app_instruments.pin import PinAppInstrument
from src.measuresys.models import Measurement, Metric

from dataclasses import dataclass, field

import pandas as pd
import os

# For parsing the log file
class RDTSCToPCMeasurement(Measurement):

    # Collect the outputted data into a DataFrame
    def collect(self, log_file):
        df = pd.DataFrame(columns=[metric.metric_id for metric in self.enabled_metrics])

        with open(log_file, 'r') as log_fd:
            for i, line in enumerate(log_fd):
                if line.startswith("Count"):
                    continue

                split_line = line.split(" ")
                entry = []
                for metric in self.enabled_metrics:
                    # Third entry split by spaces
                    if metric.metric_id == 'rdtsc':
                        entry.append(int(split_line[2]))
                    # First entry split by spaces, in hex
                    elif metric.metric_id == 'pc':
                        entry.append(int(split_line[0], base=16))

                df.loc[i] = entry

        return df


@dataclass(kw_only=True)
class AppClass(PinAppInstrument):
    app_id: str = 'rdtsc_to_pc'
    name: str = 'RDTSC-PC correlation instrument (app)'
    description: str = 'Pin object that exposes singular RDTSC and PC metric'
    exposed_measurements: list[Measurement] = field(default_factory=lambda: [RDTSCToPCMeasurement(
            description="Every 1000 instructions, take RDTSC timestamp and print with corresponding PC for that instruction.",
            name="RDTSC to PC",
            measurement_id="rdtsc_to_pc",
            metrics=[Metric(metric_id="rdtsc"), Metric(metric_id="pc")]
        )])
    src_dir: str = os.path.dirname(os.path.realpath(__file__))
