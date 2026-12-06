# Memory, storage and performance analysis

Use when the principal asks for memory usage, a RAM breakdown, flash/storage usage,
heap/stack headroom, or how memory use affects performance. Start with the
named product, exact build and existing evidence. Do not make the principal specify
all four categories before providing a useful report.

## One bounded evidence pass

Identify the acceptance question and existing ELF/map, linker regions,
partition layout, configuration and relevant runtime receipts. Reuse matching
evidence; do not rebuild or operate hardware just to produce an inventory.
Combine related collection in a saved script when useful. Keep outputs small,
retain full artifacts locally and protect credentials and memory contents.
Use existing authority for any board measurement or instrumentation change.
Do not reset counters, erase storage or allocate to exhaustion as part of a
read-only analysis. Missing measurements remain explicitly unavailable.

## Report four categories

| Area | Evidence and useful breakdown |
| --- | --- |
| Flash/storage | Physical capacity and mapped regions; bootloader, application image, secondary/update slot, scratch, settings/journal, filesystem and reserved space. Show signed-image size and partition fit, not only an ELF text total. Distinguish reserved partitions, programmed data and live filesystem usage. |
| RAM | Capacity and linker consumption by bank, including SRAMX/TCM/external RAM when present; `.data`, `.bss`, no-init, retained, DMA buffers, pools, reserved heaps and stacks. Show largest symbols/subsystems and remaining capacity. Explain load/run placement. |
| Heap/pools | Identify each allocator: kernel/system, libc, protocol/TLS, dedicated heaps, slabs and fixed pools. Report capacity, live allocations, peak, failures and available fragmentation evidence. A total-free count does not prove the largest requested block can be allocated. |
| Stacks | Per-thread, workqueue and interrupt/exception allocation, observed high-water use, spare bytes and unmeasured paths. Follow [stack safety](stack-safety.md) for static estimates, protection and worst-path validation. |

State units consistently (bytes/KiB), exact build identity and workload for
runtime readings. Keep reserved capacity separate from live use: heaps and
stacks often already occupy `.bss`/RAM totals, so do not add them twice.
Initialised RAM also needs a flash load image; those are different physical
costs. A linker region's used address span can include alignment/gaps and is
not the same number as a sum of live allocations. Treat each image separately.

## Available tools

- Zephyr `ram_report` / `rom_report` targets, ELF `size`, `nm`, `readelf`, linker
  map and partition/DTS evidence. Use installed tools and the pinned version.
  Parse locally to return the largest named owners and region totals.
- Zephyr Thread Analyzer or an existing `kernel thread stacks` shell command
  for bounded runtime stack readings. Static `.su` files and optional puncover
  call-graph reports complement these readings; see [stack safety](stack-safety.md).
- Where the configured allocator supports it, `CONFIG_SYS_HEAP_RUNTIME_STATS`
  and `sys_heap_runtime_stats_get()` provide heap statistics. Observe allocator
  synchronisation requirements; do not inspect unsynchronised structures
  concurrently. Check which heaps, libc allocators and pools are actually
  covered. Heap/slab APIs and shell commands vary by pinned configuration.
- Largest-free-block/fragmentation data may need different allocator support.
  Do not invent it from allocated/free/maximum counters. A leak claim needs
  a bounded matched workload and evidence that allocations fail to return.
- For flash writes, use existing driver/application/filesystem counters,
  traces or a separately approved instrumented build. Report bytes and erase
  counts over a named interval or operation, target regions, batching and
  observed latency. Storage occupied by code is not flash-write rate.

## Connect to performance profiling

Correlate memory evidence with the same build, input rate, payload and device
used for CPU, throughput, latency and jitter measurements. Use the existing
[SystemView/J-Link workflow](../zephyr-systemview-jlink/SKILL.md) when scheduling
or execution context is the question. Keep trace loss and instrumentation
overhead visible; profile images do not automatically prove release images.

Flash erase/program operations can stall execution or create scheduling and
bus pressure; repeated writes also consume endurance. Document actual device
erase/program limits, erase granularity and workload before estimating wear.
Free flash capacity alone says nothing about write frequency or write latency.

RAM pressure can cause allocation failures, blocking, copying or queue loss.
Memory placement, cacheability and DMA/cache coherency can affect throughput
and timing. High RAM occupancy alone does not demonstrate a slowdown, and
unused RAM is not proof that a particular heap or thread stack has capacity.

Present the main consumers and risks first, then a short table of measured
capacity/use/headroom and missing data. Recommend concrete changes ranked by
benefit and regression risk; preserve functionality unless the principal asks otherwise.
For optimisation claims, compare matched before/after measurements and check
the actual product behaviour. Label estimated benefits as estimates.

## Primary sources

Reference links; verify against the project's pinned APIs/configuration.

- [Zephyr optimisation tools and memory reports](https://docs.zephyrproject.org/latest/develop/optimizations/tools.html)
- [Zephyr memory heaps and allocator semantics](https://docs.zephyrproject.org/latest/kernel/memory_management/heap.html)
- [Zephyr Thread Analyzer](https://docs.zephyrproject.org/latest/services/debugging/thread-analyzer.html)

Assisted-by: Briar.
