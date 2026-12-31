# Kani Troubleshooting Guide

Common issues and solutions when using Kani for Rust verification.

## Verification Doesn't Terminate

### Symptom
Kani runs indefinitely without producing results.

### Causes & Solutions

**Unbounded loops:**
```rust
// Problem: Kani tries to unwind infinitely
while condition {
    // ...
}

// Solution: Add unwind bound
#[kani::proof]
#[kani::unwind(100)]
fn verify() { ... }
```

**Recursive functions without bounds:**
```rust
// Problem: Unbounded recursion
fn factorial(n: u64) -> u64 {
    if n == 0 { 1 } else { n * factorial(n - 1) }
}

// Solution: Constrain input
#[kani::proof]
#[kani::unwind(15)]
fn verify_factorial() {
    let n: u64 = kani::any();
    kani::assume(n <= 12);  // Reasonable bound
    factorial(n);
}
```

**Large symbolic types:**
```rust
// Problem: Too many possibilities
let arr: [u64; 1000] = kani::any();

// Solution: Use smaller types or constrain
let arr: [u8; 10] = kani::any();  // Much smaller state space
```

## "unwinding assertion loop N"

### Symptom
```
[Kani] warning: unwinding assertion loop 10
```

### Solution
Increase the unwind bound:
```rust
#[kani::proof]
#[kani::unwind(20)]  // Increase from default
fn verify() { ... }
```

Or globally: `cargo kani --default-unwind 20`

## UNREACHABLE Status

### Symptom
```
Check 1: verify.assertion.1
         - Status: UNREACHABLE
```

### Causes

**Over-constrained assumptions:**
```rust
// Problem: Impossible constraints
let x: u32 = kani::any();
kani::assume(x > 100);
kani::assume(x < 50);  // No valid x!

// Solution: Fix constraints, use cover! to verify
kani::assume(x > 10 && x < 100);
kani::cover!(true, "Harness is reachable");
```

**Dead code paths:**
The code path genuinely can't execute. This might be correct behavior (e.g., unreachable error handling).

## "kani crate not found"

### Symptom
```
error[E0433]: failed to resolve: use of undeclared crate or module `kani`
```

### Solution
Wrap Kani code in conditional compilation:
```rust
#[cfg(kani)]
mod verification {
    #[kani::proof]
    fn verify() {
        let x: u32 = kani::any();  // Only compiled when running Kani
    }
}
```

## "trait `Arbitrary` is not implemented"

### Symptom
```
error[E0277]: the trait bound `MyType: kani::Arbitrary` is not satisfied
```

### Solutions

**Derive macro:**
```rust
#[cfg_attr(kani, derive(kani::Arbitrary))]
struct MyType { ... }
```

**Manual implementation:**
```rust
#[cfg(kani)]
impl kani::Arbitrary for MyType {
    fn any() -> Self {
        MyType {
            field: kani::any(),
        }
    }
}
```

**For external types (workaround):**
```rust
fn any_external_type() -> ExternalType {
    // Build from symbolic primitives
    ExternalType::new(kani::any(), kani::any())
}
```

## Unexpected Verification Failures

### Arithmetic Overflow
```
Check 1: add.overflow.1
         - Status: FAILURE
         - Description: "attempt to add with overflow"
```

**Solution:** Use checked/saturating/wrapping operations:
```rust
// Instead of: a + b
a.checked_add(b)    // Returns Option<T>
a.saturating_add(b) // Clamps at max
a.wrapping_add(b)   // Wraps around
```

### Null Pointer Dereference
```
Check 1: func.pointer_dereference.1
         - Status: FAILURE
         - Description: "dereference failure: pointer NULL"
```

**Solution:** Ensure pointers are valid:
```rust
kani::assume(!ptr.is_null());
// or use references instead of raw pointers
```

### Array Index Out of Bounds
```
Check 1: func.bounds_check.1
         - Status: FAILURE
```

**Solution:** Constrain indices:
```rust
let idx: usize = kani::any();
kani::assume(idx < arr.len());
let value = arr[idx];
```

## Concrete Playback Issues

### Generating Playback Tests
```bash
cargo kani --concrete-playback=print  # Show test in stdout
cargo kani --concrete-playback=inplace  # Add to source
```

### Playback Test Fails Differently
The concrete playback uses actual Rust execution. Differences can occur due to:
- Non-determinism in the original code
- Environment differences
- Floating-point precision

## Performance Issues

### Reduce State Space
```rust
// Use smaller types
let x: u8 = kani::any();  // 256 values vs 4 billion for u32

// Constrain early
let x: u32 = kani::any();
kani::assume(x < 100);  // Constrain immediately
```

### Use Stubs
```rust
// Stub complex functions
fn mock_expensive_fn() -> u32 {
    kani::any()
}

#[kani::proof]
#[kani::stub(expensive_fn, mock_expensive_fn)]
fn verify() { ... }
```

### Use Contracts for Modular Verification
```rust
// Verify components separately
#[kani::requires(...)]
#[kani::ensures(...)]
fn component() { ... }

// Use verified contract as stub
#[kani::proof]
#[kani::stub_verified(component)]
fn verify_system() { ... }
```

## Unsupported Features

### Assembly
Kani doesn't support inline assembly. Stub it out:
```rust
#[cfg(kani)]
fn mock_asm_fn() -> u64 {
    kani::any()
}

#[kani::stub(asm_fn, mock_asm_fn)]
```

### Concurrency
Kani doesn't verify concurrent code. Structure verification to be single-threaded:
```rust
// Verify state transitions, not concurrent execution
#[kani::proof]
fn verify_state_machine() {
    // Simulate sequential operations
}
```

### Floating Point Precision
Trig functions and sqrt are over-approximated. Use stubs for precise requirements:
```rust
fn mock_sin(x: f64) -> f64 {
    let result: f64 = kani::any();
    kani::assume(result >= -1.0 && result <= 1.0);
    result
}
```

## Build Errors

### cfg(kani) Not Recognized
Add to Cargo.toml:
```toml
[lints.rust]
unexpected_cfgs = { level = "warn", check-cfg = ['cfg(kani)'] }
```

### Dependency Compilation Fails
Some dependencies use unsupported features. Options:
1. Stub the dependency functions
2. Use `--no-default-features` for the dependency
3. Create a minimal reproduction without the dependency
