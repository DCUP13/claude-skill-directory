# Kani API Reference

Complete reference for Kani's verification API and attributes.

## Core Functions

### kani::any<T>()

Creates a symbolic (nondeterministic) value representing all possible values of type T.

```rust
let x: u32 = kani::any();          // All u32 values
let opt: Option<i32> = kani::any(); // Some(any) or None
let arr: [u8; 4] = kani::any();    // All possible 4-byte arrays
```

**Type Requirements:** T must implement `kani::Arbitrary`.

**Built-in Arbitrary Types:**
- All primitive integers (i8, u8, i16, u16, i32, u32, i64, u64, i128, u128, isize, usize)
- bool, char
- Floating point (f32, f64) - with over-approximation caveats
- Arrays of Arbitrary types (up to reasonable sizes)
- Tuples of Arbitrary types
- Option<T>, Result<T, E> where T, E: Arbitrary
- NonZero variants (NonZeroU32, etc.)
- std::num::Wrapping<T>
- Ranges

### kani::any_where<T, F>(predicate: F) -> T

Creates a symbolic value constrained by a predicate.

```rust
let positive: i32 = kani::any_where(|x| *x > 0);
let bounded: u32 = kani::any_where(|x| *x >= 10 && *x <= 100);
```

Equivalent to:
```rust
let x: T = kani::any();
kani::assume(predicate(&x));
x
```

### kani::assume(condition: bool)

Constrains the verification to only consider paths where condition is true.

```rust
let x: u32 = kani::any();
kani::assume(x != 0);  // Exclude x == 0 from verification
kani::assume(x < 1000); // Further constrain range
```

**Warning:** Over-constraining with assume can make verification vacuously true. Use `kani::cover!` to verify assumptions don't exclude all paths.

### kani::assert(condition: bool, message: &str)

Asserts a property that must hold for all valid inputs.

```rust
kani::assert(result >= 0, "Result must be non-negative");
kani::assert(ptr.is_null() || valid_ptr(ptr), "Pointer must be null or valid");
```

### kani::cover!(condition, message)

Verifies that a condition is satisfiable (reachable). Use to check harnesses aren't over-constrained.

```rust
let x: u32 = kani::any();
kani::assume(x < 100);
kani::cover!(x > 50, "Values above 50 are possible");  // Should pass
kani::cover!(x > 200, "Values above 200 are possible"); // Will fail - proves over-constrained
```

## Attributes

### #[kani::proof]

Marks a function as a proof harness (entry point for verification).

```rust
#[cfg(kani)]
#[kani::proof]
fn verify_something() {
    // Verification code
}
```

### #[kani::unwind(n)]

Sets the loop unwinding bound for a specific harness.

```rust
#[kani::proof]
#[kani::unwind(20)]
fn verify_loop_heavy_code() {
    for i in 0..15 {
        // ...
    }
}
```

### #[kani::should_panic]

Expects the harness to find a failure (useful for testing Kani itself).

```rust
#[kani::proof]
#[kani::should_panic]
fn verify_expected_failure() {
    let x: u32 = kani::any();
    assert!(x < 100);  // Should fail for x >= 100
}
```

### #[kani::solver(solver)]

Specifies which SAT/SMT solver to use.

```rust
#[kani::proof]
#[kani::solver(cadical)]  // Options: minisat, cadical, kissat
fn verify_with_cadical() { }
```

### #[kani::stub(original, replacement)]

Replaces a function with a stub during verification.

```rust
fn mock_time() -> u64 {
    kani::any()  // Symbolic time
}

#[kani::proof]
#[kani::stub(std::time::SystemTime::now, mock_time)]
fn verify_time_dependent() { }
```

## Function Contracts (Experimental)

Enable with: `cargo kani -Z function-contracts`

### #[kani::requires(condition)]

Specifies a precondition (assumption about inputs).

```rust
#[kani::requires(slice.len() > 0)]
fn get_first(slice: &[u32]) -> u32 {
    slice[0]
}
```

### #[kani::ensures(predicate)]

Specifies a postcondition (guarantee about outputs).

```rust
#[kani::ensures(|result: &u32| *result <= a && *result <= b)]
fn min(a: u32, b: u32) -> u32 {
    if a < b { a } else { b }
}
```

### #[kani::modifies(target)]

Specifies which memory locations a function may modify.

```rust
#[kani::modifies(buffer)]
fn fill_buffer(buffer: &mut [u8], value: u8) {
    for b in buffer.iter_mut() {
        *b = value;
    }
}
```

### #[kani::proof_for_contract(function)]

Creates a harness that verifies a function's contract.

```rust
#[kani::proof_for_contract(safe_div)]
fn check_safe_div() {
    let a: u32 = kani::any();
    let b: u32 = kani::any();
    safe_div(a, b);
}
```

### #[kani::stub_verified(function)]

Uses a verified contract as a stub in another proof.

```rust
#[kani::proof]
#[kani::stub_verified(gcd)]  // Use gcd's contract instead of implementation
fn verify_reduce_fraction() {
    let n: u32 = kani::any();
    let d: u32 = kani::any();
    reduce_fraction(n, d);
}
```

### #[kani::recursion]

Required for recursive functions with contracts.

```rust
#[kani::requires(b != 0)]
#[kani::ensures(|r: &u32| a % *r == 0 && b % *r == 0)]
#[kani::recursion]
fn gcd(a: u32, b: u32) -> u32 {
    if b == 0 { a } else { gcd(b, a % b) }
}
```

## Implementing kani::Arbitrary

### Derive Macro

```rust
#[cfg_attr(kani, derive(kani::Arbitrary))]
#[derive(Debug, Clone)]
struct Config {
    enabled: bool,
    threshold: u32,
    mode: Mode,
}

#[cfg_attr(kani, derive(kani::Arbitrary))]
#[derive(Debug, Clone)]
enum Mode {
    Fast,
    Balanced,
    Thorough,
}
```

### Manual Implementation

```rust
#[cfg(kani)]
impl kani::Arbitrary for MyType {
    fn any() -> Self {
        // Build from symbolic primitives
        MyType {
            field1: kani::any(),
            field2: kani::any_where(|x| *x > 0),
        }
    }
}
```

### For Enums Without Derive

```rust
#[cfg(kani)]
impl kani::Arbitrary for Status {
    fn any() -> Self {
        match kani::any::<u8>() % 4 {
            0 => Status::Pending,
            1 => Status::Active,
            2 => Status::Complete,
            _ => Status::Failed,
        }
    }
}
```

## Pointer Verification

### kani::pointer_valid(ptr)

Checks if a pointer is valid for reading.

```rust
let ptr: *const u32 = ...;
kani::assume(kani::pointer_valid(ptr));
let value = unsafe { *ptr };
```

### kani::same_allocation(ptr1, ptr2)

Checks if two pointers point to the same allocation.

```rust
let arr = [1, 2, 3];
let p1 = &arr[0] as *const i32;
let p2 = &arr[2] as *const i32;
assert!(kani::same_allocation(p1, p2));
```

## Verification Output

### Success

```
RESULTS:
Check 1: verify_foo.assertion.1
         - Status: SUCCESS
         - Description: "value must be positive"

VERIFICATION:- SUCCESSFUL
```

### Failure with Counterexample

```
RESULTS:
Check 1: verify_foo.assertion.1
         - Status: FAILURE
         - Description: "value must be positive"

Concrete counterexample:
  x = -42

VERIFICATION:- FAILED
```

### Unreachable Code

```
Check 1: verify_foo.assertion.1
         - Status: UNREACHABLE
```

This means the code path is impossible given the assumptions. May indicate over-constrained harness.

## Performance Tips

1. **Use bounded types**: Prefer `u8`, `u16` over `u32`, `u64` when possible
2. **Constrain early**: Use `kani::assume` immediately after `kani::any()`
3. **Stub complex dependencies**: Replace I/O, randomness, time with symbolic stubs
4. **Set appropriate unwind bounds**: Start low, increase if needed
5. **Use contracts for modular verification**: Verify components separately, compose with `stub_verified`
