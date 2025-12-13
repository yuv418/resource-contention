# pcie-lat fork

This benchmark is a fork of Andre Richter's [pcie-lat](https://github.com/andre-richter/pcie-lat) benchmark. 

This is modified to (unsafely) allow running the latency benchmark on a device whose driver is already loaded. I explored how if driver and this benchmark could access the peripheral at the same time.
