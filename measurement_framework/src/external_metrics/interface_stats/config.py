from src.measuresys.models import ExternalMeasurementApp, Task, Measurement, Metric
from src.measuresys.errors import MissingRunnableError

from dataclasses import dataclass, field

import pandas as pd
import os

# For parsing the log file
class InterfaceStatsMeasurement(Measurement):

    # Collect the outputted data into a DataFrame
    def collect(self, log_file):
        df = pd.DataFrame(columns=[metric.metric_id for metric in self.enabled_metrics])

        with open(log_file, 'r') as log_fd:
            for i, line in enumerate(log_fd):
                entry = []
                metric_mappings = {}
                split_line = line.split(" ")
                for j in range(0, len(split_line), 2):
                    metric_mappings[split_line[j]] = split_line[j+1]

                for metric in self.enabled_metrics:
                    entry.append(int(metric_mappings[metric.metric_id]))

                df.loc[i] = entry

        return df


# Expect output in self.app_bin_outdir/app_id/client and self.app_bin_outdir/app_id/server
@dataclass(kw_only=True)
class AppClass(ExternalMeasurementApp):

    # False if client, true if server
    is_server: bool = False
    provider: str = 'external_metrics_provider'

    app_id: str = 'interface_stats'
    binary_name: str = 'interface_stats'
    name: str = 'Measure loopback interface stats'
    description: str = 'Server repeatedly measure (current_bytes_sent_over_lo - current_bytes_sent_over_lo) / (time elapsed) every RDTSC'
    exposed_measurements: list[Measurement] = field(default_factory=lambda: [InterfaceStatsMeasurement(
            description="take RDTSC timestamp",
            name="RDTSC to interface stats",
            measurement_id="lo_bytes_rdtsc",
            metrics=[Metric(metric_id="rdtsc"), Metric(metric_id="delta_bytes"), Metric(metric_id="bytes_out"), Metric(metric_id="bytes_out_last"), Metric(metric_id="rdtsc_last")]
        )])
    src_dir: str = os.path.dirname(os.path.realpath(__file__))

    outfile_path: str | None = None

    # TODO can we just specify the stdout file to the task?
    def with_outdirs(self, log_outdir: str, bin_outdir: str):
        super().with_outdirs(log_outdir, bin_outdir)
        self.outfile_path = os.path.join(self.log_outdir, f"{self.binary_name}_stdout.log")

    def setup_task(self, **kwargs):
        super().setup_task(**kwargs)
        if self.task:
            self.task.write_output = True
            self.outfile_path = self.task.outfile_path

    def outfile(self):
        if self.outfile_path:
            return self.outfile_path
        else:
            return super().outfile()
