# Stack usage and overflow control

Use when adding or changing RTOS tasks, callbacks, crypto, flash, networking,
logging or update paths, or investigating an unexplained timeout or fault.
Applies to each application and bootloader image separately.

## Establish the budget

- Identify the executing thread for every deep callback. Workqueue callbacks
  consume the workqueue stack, not a separate stack owned by the callback.
- Include main/init, idle, logger, shell, system and dedicated workqueues,
  network/USB, update workers, and interrupt/exception stacks. Note which
  execution contexts can nest and how the architecture stacks exceptions.
- Record exact image/config/toolchain identity, stack allocation, expected deep
  paths and a justified margin in bytes and percent. Free heap or total SRAM
  is not stack headroom. Raising a stack also consumes the shared RAM budget.
- Reassess when compiler/LTO/optimisation, libraries, logging, interrupt nesting
  or feature configuration changes. Do not reuse a diagnostic build's margin
  as proof for a different production image.

## Build-time tools

- With the pinned Zephyr/toolchain, enable `CONFIG_STACK_USAGE=y` for GCC `.su`
  per-function reports. Where supported, use `CONFIG_CALLGRAPH_INFO=y` and
  Zephyr's `puncover` target to examine call chains. Use an already authorised
  tool installation; this guidance does not authorise package installation.
- Consider `-Wstack-usage=<bytes>` and `-Wframe-larger-than=<bytes>` for
  project-selected function budgets. They are function/frame diagnostics,
  not whole-thread or interrupt-nesting bounds. Large automatic arrays and
  structures, VLAs, recursion and deep library calls need explicit attention.
- Static reports can miss indirect callbacks, recursion bounds, assembly,
  precompiled libraries or dynamic allocation. Record these gaps. Do not
  label a partial call graph a guaranteed worst-case bound.
- Prefer bounded machine-readable reports and project-specific CI comparisons
  to repeatedly opening a server. Zephyr documents non-interactive puncover
  JSON reports; check availability in the pinned version before using them.

## Runtime measurement

- Zephyr's Thread Analyzer supports on-demand `thread_analyzer_run()` and
  `thread_analyzer_print()`. Use a bounded observation at meaningful test
  boundaries; do not add periodic logging or monitoring without authorisation.
- Existing `kernel thread stacks` shell support can report each thread's size,
  unused bytes and usage. `CONFIG_INIT_STACKS=y` and `CONFIG_THREAD_STACK_INFO=y`
  support fill-pattern/high-water inspection. The API
  `k_thread_stack_space_get()` offers a programmatic reading when enabled.
- Fill-pattern measurements describe touched stack memory on exercised paths.
  Untouched allocations and unexecuted paths can make them optimistic. Combine
  them with static evidence and the required margin; a low observed peak alone
  is not a mathematical worst-case proof.
- Exercise maximum supported payloads, full upload/erase/write/hash/signature
  paths, normal and rejected images, authentication/connection errors,
  interrupted operations, retry/recovery paths, and allowed interrupt or
  logging pressure. Preserve acquisition/update exclusion; do not manufacture
  concurrency that the product deliberately forbids.
- Capture before/after high-water results at full upload and confirmation,
  before a reboot clears them. Record configured/usable size, used, spare and
  tested workload. Distinguish supported thread/IRQ data from unavailable data.
- Set acceptance thresholds from the call paths, measurement limits and
  product risk. Fail tests/CI on a violated bound or new unexplained regression.
  Never shrink a stack based only on an idle sample or boot smoke.

## Protection and fault handling

- Preserve supported `CONFIG_HW_STACK_PROTECTION`. It detects some overflows
  but does not guarantee that adjacent memory was unharmed. Software
  `CONFIG_STACK_SENTINEL` detects corruption later and is not memory isolation.
  Options and combinations depend on architecture and the pinned Kconfig.
- `CONFIG_STACK_CANARIES` detects corruption of instrumented function frames;
  it is complementary to a thread-stack boundary guard. A canary failure does
  not by itself establish exhaustion of the entire thread stack.
- Never turn off guards, canaries, assertions or fault reporting to make a
  workload pass. Any security-control change follows the existing approval
  rules. No arbitrary large-stack increase counts as a verified repair.
- Treat stack corruption as a release blocker. Stop uncertain writes. Preserve
  the exact ELF, fatal reason, current thread, exception status and available
  stack state before reset. Protect secrets in stack/memory dumps. Debugger
  activity requires existing device authority and must leave the target in a
  known state; a probe-assisted diagnosis is not a probe-free update proof.
- On Cortex-M, a stack-limit UsageFault can produce an invalid exception frame;
  the reported instruction address may not identify the triggering call. Fault
  handling may clear hardware flags. Retain evidence early rather than assuming
  zero flags after a fault mean no fault happened.
- Repair the cause, check the total RAM impact, repeat the original full
  workload on the target and prove adequate margin. For firmware updates, also
  verify restart, expected running image and confirmation, then the relevant
  interrupted/rejection/rollback tests. A responsive host or successful upload
  acknowledgement does not establish a healthy controller.

## Primary sources

Checked online on 16 October 2026; verify against the project's pinned version.

- [Zephyr Thread Analyzer](https://docs.zephyrproject.org/latest/services/debugging/thread-analyzer.html)
- [Zephyr fatal errors and stack protection](https://docs.zephyrproject.org/latest/kernel/services/other/fatal.html)
- [Zephyr optimisation tools and puncover](https://docs.zephyrproject.org/latest/develop/optimizations/tools.html)
- [GCC static stack usage reports](https://gcc.gnu.org/onlinedocs/gnat_ugn/Static-Stack-Usage-Analysis.html)
- [GCC warning options](https://gcc.gnu.org/onlinedocs/gcc/Warning-Options.html)

Assisted-by: Briar.
