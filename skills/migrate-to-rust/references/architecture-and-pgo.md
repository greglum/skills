# Safe Rust Architecture, LLVM PGO, and Reliability Guide

Reference material for Stage 1 architectural design and Stage 2 implementation, PGO tuning, and safety checks.

## 1. Safe Rust Idioms and Module Structure

- **Compile-time safety gate**: place `#![forbid(unsafe_code)]` at the root of `src/lib.rs` and `src/main.rs`. The compiler then rejects `unsafe` blocks, raw pointer dereferences, and `unsafe fn` definitions across the crate.
- **Module size and cohesion**: keep each `.rs` file at or below the `migration_check.py scan` default `--max-loc 400` non-blank LOC target (and strictly below a 600 non-blank LOC hard cap). Split large legacy files by independent responsibility: domain types and errors, deterministic PRNG and math primitives, simulation or compute kernels, and CLI or file I/O.
- **Zero-allocation SoA and auto-vectorization**: convert pointer-heavy Array-of-Structs (`Vec<Node>`) layouts into Struct-of-Arrays (`struct Grid { x: Vec<f64>, y: Vec<f64>, ... }`). Pre-allocate scratch buffers outside hot loops and iterate over contiguous slices via `chunks_exact`, `windows`, and `zip` so LLVM auto-vectorizes cleanly in 100% safe Rust.
- **Deterministic PRNG state**: keep RNG state explicit (`struct RngState(u64)`) rather than hidden thread-local globals. Match the legacy seed schedule when verifying exact trajectories, or isolate PRNG differences behind an adapter trait during A/B parity testing.
- **Documentation and doctests**: add `//!` module docs and `///` docstrings on every public item stating invariants, units, coordinate frames, `# Errors`, and runnable doctests exercised by `cargo test --doc`.

## 2. Six-Section Stage 1 Blueprint Structure

Organize the Stage 1 design note into these six sections:

1. **Legacy Census and Latent Bugs**: summarize the `before` scan from `migration_ledger.json` (file count, non-blank LOC, oversized files, nesting depth, raw pointers, manual allocations, unsafe string calls) and list every discovered latent bug (uninitialized state, out-of-bounds read, integer overflow, null or division bug, precision loss) with exact `file:line` citations.
2. **Target Safe Rust Crate Layout**: diagram the `#![forbid(unsafe_code)]` module tree (`<= 400` LOC target per file) and map legacy symbols to Rust modules and types.
3. **API and Call-Site Modernization**: show concrete before/after snippets replacing out-parameters, mutable globals, and raw buffers with owned values, slices, builders, and typed `Result` returns.
4. **Test, Property, and Parity Strategy**: specify unit tests, doctests, `proptest` invariants, deterministic seed lists, output format (`json`, `csv`, or `text`), `--max-abs-error` / `--max-rel-error` tolerances, and strict NaN/Inf rejection.
5. **Four-Stage Benchmark and PGO Plan**: define the exact workload command and measurement plan for `legacy_baseline`, `safe_rust`, `soa_simd`, and `pgo_lto` (or `-Ctarget-cpu=native` fallback).
6. **Phased Roadmap and Open Questions**: sequence Stage 2 module ports and record any unresolved assumptions or runtime questions.

## 3. LLVM Profile-Guided Optimization (PGO) Pipeline

Add release settings to `Cargo.toml` before running PGO benchmarks:

```toml
[profile.release]
opt-level = 3
lto = "fat"
codegen-units = 1
panic = "abort"
```

1. **Locate `llvm-profdata`**: inspect the active sysroot or `PATH` without installing tools unasked:

   ```sh
   rustc --print sysroot
   command -v llvm-profdata || find "$(rustc --print sysroot)" -name llvm-profdata 2>/dev/null
   ```

2. **Build an instrumented binary**: clear any stale profile folder first, then compile with instrumentation:

   ```sh
   rm -rf ./pgo-data
   RUSTFLAGS="-Cprofile-generate=./pgo-data" cargo build --release
   ```

3. **Run representative workloads**: execute `./target/release/<bin>` across 3 to 5 deterministic seeds or representative inputs so branch weights and loop trip counts reflect real workloads.
4. **Merge profiles and compile the final PGO binary**:

   ```sh
   llvm-profdata merge -o ./pgo-data/merged.profdata ./pgo-data
   RUSTFLAGS="-Cprofile-use=./pgo-data/merged.profdata -Cllvm-args=-pgo-warn-missing-function" cargo build --release
   ```

5. **Fallback when `llvm-profdata` is absent**: build with target-tuned optimization plus `Cargo.toml` fat LTO and log the benchmark stage as `pgo_fallback_native`:

   ```sh
   RUSTFLAGS="-C target-cpu=native" cargo build --release
   ```

6. **Re-verify before recording timings**: run `cargo test --all-targets` and `python3 <skill>/scripts/migration_check.py parity` on the final release binary before recording `pgo_lto` or `pgo_fallback_native` in the ledger.

## 4. Safety and Reliability Audit Checklist

Use this checklist before finalizing Stage 2 code and tests:

- **Unavoidable FFI or unsafe boundary isolation**: keep `#![forbid(unsafe_code)]` on the main application crate. If a low-level system or hardware interface genuinely requires `unsafe`, isolate it inside a dedicated small adapter crate with written safety invariants, check pointer non-nullness, alignment, and element bounds before building slices, and convert raw status codes into typed Rust errors at the wrapper edge.
- **Concurrency, `Send`/`Sync`, and lock discipline**: never hold a `Mutex` or `RwLock` guard across `.await` or blocking I/O. Define one lock acquisition order when multiple locks exist, prefer scoped threads, channels, or immutable snapshots over shared mutable globals, and verify thread-safety assumptions on any wrapper boundary.
- **Panic and DoS removal on untrusted input**: replace direct indexing (`slice[i]`), `.unwrap()`, `.expect()`, and `panic!()` on parsed or external inputs with `.get()`, `Result` propagation, and `try_into()`. Use `checked_*` or `saturating_*` integer math for buffer sizes and offsets, and reject oversized declared lengths before calling `Vec::with_capacity`.
- **Async runtime hygiene**: keep blocking filesystem calls and CPU-bound loops off async worker threads by offloading work to `spawn_blocking` or dedicated thread pools. Make async operations cancellation-safe so a dropped future leaves state consistent, and use bounded channels to apply backpressure.

## Provenance and Recheck Trigger

- Workflow, PGO staircase, and SoA design concepts adapted from `google/skills` `migrate-to-rust` (`10c799ee69bc`, Apache-2.0, observed 2026-11-27).
- Boundary isolation, concurrency, panic/DoS, and async checklist concepts informed by `trailofbits/skills` `rust-review` (`149d7b21f406`, CC-BY-SA-4.0, observed 2026-11-27; high-level checklist concepts only, original prose).
- **Recheck trigger**: re-verify `RUSTFLAGS` profile flags (`-Cprofile-generate`, `-Cprofile-use`), `llvm-profdata` discovery under `rustc --print sysroot`, and `Cargo.toml` release defaults whenever upgrading Rust toolchains or targeting non-LLVM codegen backends.
