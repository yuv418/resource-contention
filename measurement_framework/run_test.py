import os
import importlib.util, sys
from src.measuresys.data_processing import merge_by_approx
from src.measuresys.models import Measurement, App, Compilable, Task
from src.measuresys.errors import InvalidInstrumentConfigError
from src.measuresys.common_tasks import SleepTask
from src.measuresys import helpers

import hvplot.pandas
import hvplot


# Provider -> metric mapping
app_instrument_database = {

}


#def build_instrument_db():



#def run_test(benchmark_name, app_instrument ):



# Given an ent, and instrument_mapping
def scan_dirent(ent_path, exclude_list=[]):
    ent_path = os.path.abspath(ent_path)
    instrument_mapping = {}

    for instrument_dir in os.scandir(ent_path):

        if instrument_dir.is_dir() and instrument_dir.name not in exclude_list + ["__pycache__"]:

            spec = importlib.util.spec_from_file_location(os.path.basename(ent_path), os.path.join(instrument_dir.path, "config.py"))
            if spec != None:
                module = importlib.util.module_from_spec(spec)
                if spec.loader:
                    spec.loader.exec_module(module)
                else:
                    raise InvalidInstrumentConfigError(f"Malformed configuration in {instrument_dir.path}")
            else:
                raise InvalidInstrumentConfigError(f"Missing configuration in {instrument_dir.path}")

            instrument_mapping[module.AppClass.app_id] = module.AppClass
    return instrument_mapping

def scan_benchmarks():
    return scan_dirent('src/benchmarks', ['common'])

def scan_external_app_instruments():
    external_app_instruments = {}

    for ent in os.scandir('src/external_app_instruments'):
        external_app_instruments[ent.name] = scan_dirent(ent.path)

    return external_app_instruments

def scan_external_metrics():
    return scan_dirent('src/external_metrics', ['common'])

def build_db():
    external_app_instruments = scan_external_app_instruments()
    benchmarks = scan_benchmarks()
    external_metrics = scan_external_metrics()

    library = external_app_instruments
    library['benchmarks'] = benchmarks
    library['external_metrics'] = external_metrics

    return library

def run_experiment(task_list, extract_ts=None):
    if not extract_ts:
        log_outdir = os.path.abspath(f'metrics/{helpers.metric_ts()}/')
    else:
        log_outdir = os.path.abspath(f'metrics/{extract_ts}/')
    bin_outdir = os.path.abspath("out")

    os.makedirs(log_outdir, exist_ok=True)
    os.makedirs(bin_outdir, exist_ok=True)

    print("Writing to log outdir " + log_outdir)

    # 1. Take the task list, then set the output directories for every task (this is recurisve inside the model structure)
    # 2. Run everything in the task list sequentially. Background tasks do background task things
    # 3. Return the outdir?

    for item in task_list:
        if isinstance(item, Compilable):
            item.with_outdirs(log_outdir=log_outdir, bin_outdir=bin_outdir)
            if not extract_ts:
                item.compile_all()
            elif isinstance(item, Task):
                item.outdir = bin_outdir

    if not extract_ts:
        for item in task_list:
            item.run()

        for item in task_list:
            if isinstance(item, Compilable):
                if item.task:
                    item.task.kill()
            elif isinstance(item, Task):
                item.kill()

    dfs = {}

    # with each log_outdir, collect the required measurements
    for item in task_list:
        if isinstance(item, Compilable):
            dfs[item.app_id] = item.extract_measurements()


    return dfs # (log_outdir, bin_outdir)

db = build_db()
print(db)

# client_ssh = SshConnection(creentials)
# server_ssh = SshConnection(credential)

task_list = [
    db['external_metrics']['interface_stats']()
        .with_measurements([('lo_bytes_rdtsc', ['rdtsc', 'delta_bytes', 'bytes_out'])])
        .with_background(),
    SleepTask(sleep_time=1),
    db['pin']['rdtsc_to_pc']()
        .with_runnable(db['benchmarks']['send_30_bytes']().server())
        .with_background(),
    SleepTask(sleep_time=2),
    db['benchmarks']['send_30_bytes'](),
    SleepTask(sleep_time=3),
]

# only collect metrics is for getting past run data - TODO
dfs = run_experiment(task_list) # extract_ts="20250512_132156")

print(dfs)


merged_df = merge_by_approx(dfs['rdtsc_to_pc']['rdtsc_to_pc'], dfs['interface_stats']['lo_bytes_rdtsc'], 'rdtsc')
merged_df['diff'] = merged_df['rdtsc'] - merged_df['left_rdtsc']

p = merged_df['left_rdtsc'].hvplot()
p1 = dfs['interface_stats']['lo_bytes_rdtsc']['rdtsc'].hvplot()
p2 = merged_df.hvplot()
print(dfs['interface_stats']['lo_bytes_rdtsc']['rdtsc'])
bytes_out = dfs['interface_stats']['lo_bytes_rdtsc']['bytes_out']
print(f'start with {bytes_out[0]} end with {bytes_out.tail(1)} diff {bytes_out.tail(1) - bytes_out[0]}')
print(merged_df)
hvplot.show(p + p1 + p2)


"""
SshTask([
    db['benchmarks']['send_30_bytes'](),
])
"""



"""

rdtsc_to_pc = external_app_instruments['pin']['rdtsc_to_pc'](log_outdir = log_outdir, bin_outdir = bin_outdir)
rdtsc_to_pc.runnable = benchmarks['send_30_bytes'](log_outdir = log_outdir, bin_outdir = bin_outdir, is_server = True)
rdtsc_to_pc.runnable.compile()
rdtsc_to_pc.compile()
#rdtsc_to_pc.run(bg=True)
rdtsc_to_pc.run()

client = benchmarks['send_30_bytes'](log_outdir = log_outdir, bin_outdir = bin_outdir, is_server = False)
"""
#instruments['pin']['rdtsc_to_pc'].run()


# Step 1: specify all applications you're going to use, so that the system can instantiate it, compile it, etc.
# Then the system will expose the different apps and you can piece everything together and run it.
# TODO: How to expose this?
