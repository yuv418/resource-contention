# Measurement Framework

This framework helps and will help utomate future experiments in our study of contention.

## App Metrics

These are instrumented metrics that can be profiled from the application. For example, getting the performance counter. Correlated with corresponding RDTSC.

In `src/external_app_instruments`, there is a Pin instrument that prints a `(timestamp, PC)` tuple, which we can correlate to other metrics to understand how applications behave over time. **Pin must be installed in `/opt/pin` for this to work.**

## External Metrics

These are instrumented metrics that can be profiled from the application. For example, getting the current network bandwidth, IIO occupancy, etc. Correlated with corresponding RDTSC.

In `src/external_metrics`, there is currently a program that uses the Netlink API to use bytes sent on the loopback interface. This comes in a `(timestamp, bytes_sent)` sort of output. We can estimate network bandwidth utilization based on this.

## Benchmarks

Micro or large benchmarks. Every benchmark comes with a `Makefile` and `__init__.py`. 
The makefile some variables that will get define when autocompiled for a benchmark

In `src/benchmarks`, there is currently one benchmark that runs a client and server, where the client sends 30 bytes over UDP multiple times to the server.

## Running an Experiment

Experiments are an abstraction that auto-compile, run dynamic analysis tools, and run different programs in a certain order. As an example from `run_test.py`:

```python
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

dfs = run_experiment(task_list) 
```

## Future Work

- Support to automatically run benchmarks on different servers over SSH and collect the data.

