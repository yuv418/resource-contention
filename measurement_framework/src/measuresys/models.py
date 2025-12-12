from dataclasses import dataclass, field
from typing import Generic
from datetime import datetime

import pandas as pd
import typing
import time

from src.measuresys.errors import InvalidMeasurementIdError, NotRunnableError

import os
import subprocess


@dataclass
class Metric:
    metric_id: str
    description: str = ''
    name: str = ''

@dataclass
class Measurement:
    description: str
    name: str
    measurement_id: str

    # List of exposed fields
    metrics: list[Metric]
    enabled_metrics: list[Metric] | None = None

    # Enable all metrics by default
    def __post_init__(self):
        if not self.enabled_metrics:
            self.enabled_metrics = self.metrics

    # Outdir has timestamp etc
    def outfile(self, outdir):
        return f"{outdir}/{self.measurement_id}_.log"


    # Collect the metric data and write to the appropriate file
    def with_enabled_metrics(self, metric_ids: list[str] | None):
        if metric_ids == None:
            metric_ids = [metric.metric_id for metric in self.metrics]

        self.enabled_metrics = [metric for metric in self.metrics if metric.metric_id in metric_ids]

        return self

    # A default log file should just read and output a CSV file.
    def collect(self, log_file):
        if self.enabled_metrics == None:
            return None

        df = pd.read_csv(log_file)
        cut_df = df[[metric.metric_id for metric in self.enabled_metrics]]

        return cut_df

@dataclass
class Task:
    command: str
    args: list[str]
    # This is where the stdout/stderr files should be dumped
    command_name: str
    outdir: str

    bg: bool

    write_output: bool = False

    completion_tasks: list['Task'] = field(default_factory=lambda: [])
    wait_time: int = 0


    outfile: int | None = None
    errfile: int | None = None

    def __post_init__(self):
        self.outfile_path = os.path.join(self.outdir, f'{self.command_name}_stdout.log')
        self.errfile_path = os.path.join(self.outdir, f'{self.command_name}_stderr.log')

    # Wait time is for background
    def after_completion(self, completion_tasks=[], wait_time=0):
        # After the completion, run all the tasks in order.
        self.completion_tasks = completion_tasks
        self.wait_time = wait_time

    # Blocks if not bg
    # TODO: make it so that you can write to "RAM" first and then write the output file when the program terminates
    # TODO: pass file descriptors that python opens to the program so that it can write directly to those files, or if those files
    # are part of a ramdisk it makes things easier.
    def run(self):
        self.command_args = [self.command] + self.args
        print(f"TASK: Running {' '.join(self.command_args)}")

        if self.write_output:
            print("writing output")
            # TODO: will this close the file properly?
            self.outfile = os.open(self.outfile_path, os.O_CREAT | os.O_RDWR)
            self.errfile = os.open(self.errfile_path, os.O_CREAT | os.O_RDWR)
            self.proc = subprocess.Popen(self.command_args, stdout=self.outfile, stderr=self.errfile)
        else:
            self.proc = subprocess.Popen(self.command_args)

        if not self.bg:
            self.proc.wait()
            # After n seconds, run the bg_tasks array in order (anded to each other)
        else:
            # TODO: make this bashable
            time.sleep(self.wait_time)

        for task in self.completion_tasks:
            task.run()

    def kill(self):
        if self.bg:
            print("Killing " + ' '.join(self.command_args))
            self.proc.terminate()
            if self.outfile:
                os.close(self.outfile)
            if self.errfile:
                os.close(self.errfile)

        for task in self.completion_tasks:
            if task.bg:
                print("Killing " + ' '.join(task.command_args))
                task.proc.terminate()


# Anything compilable, like client/server
# What if an external app instrument exposes multiple things?
@dataclass(kw_only=True)
class Compilable():
    src_dir: str
    exposed_measurements: list[Measurement]

    provider: str
    description: str
    name: str
    app_id: str

    # Where the output for this compilable goes (stdout, metrics, etc.)
    log_outdir: str = "."
    bin_outdir: str = "."

    compiled: bool = False
    task: Task | None = None

    bg: bool = False

    completion_list: list['Task | Compilable'] = field(default_factory=lambda: [])

    # Metrics that will be collected when you run the benchmark
    # TODO: Use these metrics when setup_task is called and also for extraction.
    enabled_measurements: list[Measurement] | None = None

    def __post_init__(self):
        if not self.enabled_measurements:
            self.enabled_measurements = self.exposed_measurements

    # [ 'rdtsc_to_pc', ['lo_bytes_rdtsc', ['rdtsc', 'bytes_out']] ]
    def with_measurements(self, measurements: list[str | tuple[str, list[str]]]):
        self.enabled_measurements = []
        measurement_ids = []

        for i in self.exposed_measurements:
            measurement_ids.append(i.measurement_id)

        for measurement in measurements:
            if isinstance(measurement, tuple):
                chosen_measurement_id = measurement[0]
                enabled_metrics: list[str] = measurement[1]
            else:
                chosen_measurement_id = measurement
                enabled_metrics = None

            if chosen_measurement_id not in measurement_ids:
                raise InvalidMeasurementIdError("Measurement id " + measurement[0] + " is not in the list of exposed measurements.")

            # TODO: Check deepcopy stuff here
            chosen_measurement = self.exposed_measurements[measurement_ids.index(chosen_measurement_id)].with_enabled_metrics(enabled_metrics)
            self.enabled_measurements.append(chosen_measurement)

        return self

    def with_completion_list(self, completion_list: list['Task | Compilable']):
        self.completion_list = completion_list
        return self

    def with_background(self, bg=True):
        self.bg = bg
        return self

    def with_outdirs(self, log_outdir, bin_outdir):
        self.log_outdir = log_outdir
        self.bin_outdir = bin_outdir

        for task in self.completion_list:
            if type(task) == Compilable:
                task.with_outdirs(self.log_outdir, self.bin_outdir)
            else:
                task.outdir = bin_outdir
        return self


    # This is for an application who wants to output aggregate metric data to a file
    def outfile(self):
        return f"{self.log_outdir}/{self.app_id}.log"

    # This is to build up a run command
    def metric_envvars(self, metric):
        return {
            f"OUT_METRIC_{metric.inst_id.upper()}_FILE": metric.outfile(),
            f"OUT_METRIC_{metric.inst_id.upper()}": True
        }

    def setup_task(self, metric_ids=[], extra_args=[]):
        pass

    def run(self, **kwargs):
        if not self.compiled:
            raise NotRunnableError("You must compile this program first before running it.")

        self.setup_task(**kwargs)

        for i in range(len(self.completion_list)):
            if self.task:
                if type(self.completion_list[i]) == Compilable:
                    self.completion_list[i].setup_task()
                    self.task.completion_tasks[i] = self.completion_list[i].task
                else:
                    self.task.completion_tasks[i] = self.completion_list[i]

        if self.task:
            self.task.run()
        else:
            raise NotRunnableError("Check your instrument implementation: setup_task did not set a task.")

    def extract_measurements(self):
        # TODO: Should we warn if the enabled measurements are empty?
        print(f"Extracting measurements for {self.app_id}")

        item_measure_dfs = {}
        if self.enabled_measurements:
            for measurement in self.enabled_measurements:
                enabled_metric_ids = [m.metric_id for m in measurement.enabled_metrics]
                print(f"\tReading measurement {measurement.measurement_id} with enabled fields {enabled_metric_ids}")
                item_measure_dfs[measurement.measurement_id] = measurement.collect(self.outfile())
        return item_measure_dfs

    def compile(self):
        self.compiled = True

    def compile_all(self):
        for it in self.completion_list:
            if type(it) == Compilable:
                it.compile_all()

        self.compile()
        print()


# A client-server architecture application would have two of these
@dataclass
class App(Compilable):
    binary_name: str = ''

    def setup_task(self, metric_ids=[], extra_args=[]):
        binary_path = os.path.join(self.app_bin_outdir, self.app_id)
        # TODO: metric ids
        self.task = Task(binary_path, [] + extra_args, f"{self.app_id}", self.log_outdir, self.bg)

    def compile(self):
        print(f"Compiling {os.path.abspath(self.src_dir)}")

        self.app_bin_outdir = f"{self.bin_outdir}/{self.app_id}"
        command = f"make OUTDIR={self.app_bin_outdir} -C {self.src_dir}"

        print(f"Running {command}")

        os.makedirs(self.app_bin_outdir, exist_ok=True)
        os.system(command)

        self.compiled = True


# Like pintool, something external to the application that instruments the application.
@dataclass
class ExternalAppInstrument(Compilable):
    runnable: App | None = None

    def with_runnable(self, runnable: App):
        self.runnable = runnable
        return self

    def with_outdirs(self, log_outdir, bin_outdir):
        super().with_outdirs(log_outdir, bin_outdir)

        if self.runnable:
            self.runnable.with_outdirs(self.log_outdir, self.bin_outdir)
        return self

    def compile_all(self):
        super().compile_all()

        if self.runnable:
            self.runnable.compile_all()

# These are instruments that are captured as separate processes
# eg. network bandwidth, or PCIE bandwidth, etc.
@dataclass(kw_only=True)
class ExternalMeasurementApp(App):
    pass
