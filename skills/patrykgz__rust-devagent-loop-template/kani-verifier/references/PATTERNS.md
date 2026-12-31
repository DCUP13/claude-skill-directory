# Kani Verification Patterns

Common patterns and real-world examples for Kani verification.

## Pattern: Safe Wrapper Verification

Verify that a safe wrapper around unsafe code is actually safe.

```rust
pub struct SafeBuffer {
    data: [u8; 256],
    len: usize,
}

impl SafeBuffer {
    pub fn new() -> Self {
        SafeBuffer { data: [0; 256], len: 0 }
    }

    pub fn push(&mut self, byte: u8) -> bool {
        if self.len < 256 {
            self.data[self.len] = byte;
            self.len += 1;
            true
        } else {
            false
        }
    }

    pub fn get(&self, idx: usize) -> Option<u8> {
        if idx < self.len {
            Some(self.data[idx])
        } else {
            None
        }
    }
}

#[cfg(kani)]
mod verification {
    use super::*;

    #[kani::proof]
    #[kani::unwind(5)]
    fn verify_buffer_safety() {
        let mut buf = SafeBuffer::new();

        // Push some symbolic bytes
        for _ in 0..4 {
            let byte: u8 = kani::any();
            buf.push(byte);
        }

        // Verify get is always safe
        let idx: usize = kani::any();
        let result = buf.get(idx);

        // If we get Some, it should be within bounds
        if let Some(_) = result {
            assert!(idx < buf.len);
        }
    }

    #[kani::proof]
    fn verify_push_increases_len() {
        let mut buf = SafeBuffer::new();
        kani::assume(buf.len < 256);

        let old_len = buf.len;
        let byte: u8 = kani::any();

        let success = buf.push(byte);

        if success {
            assert!(buf.len == old_len + 1);
        }
    }
}
```

## Pattern: State Machine Verification

Verify state transitions are valid.

```rust
#[derive(Clone, Copy, PartialEq)]
#[cfg_attr(kani, derive(kani::Arbitrary))]
pub enum ConnectionState {
    Disconnected,
    Connecting,
    Connected,
    Disconnecting,
}

pub struct Connection {
    state: ConnectionState,
}

impl Connection {
    pub fn connect(&mut self) -> bool {
        match self.state {
            ConnectionState::Disconnected => {
                self.state = ConnectionState::Connecting;
                true
            }
            _ => false,
        }
    }

    pub fn on_connected(&mut self) -> bool {
        match self.state {
            ConnectionState::Connecting => {
                self.state = ConnectionState::Connected;
                true
            }
            _ => false,
        }
    }

    pub fn disconnect(&mut self) -> bool {
        match self.state {
            ConnectionState::Connected => {
                self.state = ConnectionState::Disconnecting;
                true
            }
            _ => false,
        }
    }
}

#[cfg(kani)]
mod verification {
    use super::*;

    #[kani::proof]
    fn verify_no_invalid_transitions() {
        let initial: ConnectionState = kani::any();
        let mut conn = Connection { state: initial };

        // Simulate arbitrary sequence of operations
        let op: u8 = kani::any();
        match op % 3 {
            0 => { conn.connect(); }
            1 => { conn.on_connected(); }
            _ => { conn.disconnect(); }
        }

        // State should always be valid (enum guarantees this)
        // But we can verify specific properties:

        // Can't be Connected without going through Connecting
        if initial == ConnectionState::Disconnected {
            assert!(conn.state != ConnectionState::Connected);
        }
    }
}
```

## Pattern: Numeric Algorithm Verification

Verify mathematical properties of algorithms.

```rust
pub fn safe_average(a: u32, b: u32) -> u32 {
    // Naive: (a + b) / 2 can overflow
    // Safe version:
    a / 2 + b / 2 + (a % 2 + b % 2) / 2
}

pub fn checked_multiply(a: u32, b: u32) -> Option<u32> {
    a.checked_mul(b)
}

#[cfg(kani)]
mod verification {
    use super::*;

    #[kani::proof]
    fn verify_safe_average() {
        let a: u32 = kani::any();
        let b: u32 = kani::any();

        let result = safe_average(a, b);

        // Result should be between a and b (inclusive of min)
        let min = std::cmp::min(a, b);
        let max = std::cmp::max(a, b);

        assert!(result >= min);
        assert!(result <= max);
    }

    #[kani::proof]
    fn verify_average_no_overflow() {
        let a: u32 = kani::any();
        let b: u32 = kani::any();

        // This will complete without overflow errors
        let _ = safe_average(a, b);
    }

    #[kani::proof]
    fn verify_checked_multiply_soundness() {
        let a: u32 = kani::any();
        let b: u32 = kani::any();

        match checked_multiply(a, b) {
            Some(result) => {
                // If Some, the multiplication didn't overflow
                // and result == a * b (in mathematical sense)
                assert!(result / a == b || a == 0);
            }
            None => {
                // If None, multiplication would overflow
                // We can verify this by checking a * b > u32::MAX
                // (but can't directly compute it!)
                kani::cover!(true, "Overflow case is reachable");
            }
        }
    }
}
```

## Pattern: Option/Result Handling

Verify error handling is correct.

```rust
pub fn parse_and_double(s: &str) -> Result<u32, &'static str> {
    let n: u32 = s.parse().map_err(|_| "parse error")?;
    n.checked_mul(2).ok_or("overflow")
}

pub fn get_or_default(opt: Option<u32>, default: u32) -> u32 {
    opt.unwrap_or(default)
}

#[cfg(kani)]
mod verification {
    use super::*;

    #[kani::proof]
    fn verify_get_or_default_never_panics() {
        let opt: Option<u32> = kani::any();
        let default: u32 = kani::any();

        // Should never panic
        let result = get_or_default(opt, default);

        // Verify semantics
        match opt {
            Some(v) => assert!(result == v),
            None => assert!(result == default),
        }
    }

    // Note: We can't easily verify parse_and_double because
    // kani::any::<String>() isn't practical. Use concrete cases or
    // verify the numeric logic separately.
}
```

## Pattern: Container Invariants

Verify data structure invariants are maintained.

```rust
pub struct SortedVec {
    data: Vec<u32>,
}

impl SortedVec {
    pub fn new() -> Self {
        SortedVec { data: Vec::new() }
    }

    pub fn insert(&mut self, value: u32) {
        let pos = self.data.partition_point(|&x| x < value);
        self.data.insert(pos, value);
    }

    pub fn is_sorted(&self) -> bool {
        self.data.windows(2).all(|w| w[0] <= w[1])
    }

    pub fn contains(&self, value: u32) -> bool {
        self.data.binary_search(&value).is_ok()
    }
}

#[cfg(kani)]
mod verification {
    use super::*;

    #[kani::proof]
    #[kani::unwind(6)]
    fn verify_insert_maintains_sorted() {
        let mut vec = SortedVec::new();

        // Insert several symbolic values
        for _ in 0..5 {
            let v: u32 = kani::any();
            vec.insert(v);
            assert!(vec.is_sorted(), "Must remain sorted after insert");
        }
    }

    #[kani::proof]
    #[kani::unwind(5)]
    fn verify_insert_then_contains() {
        let mut vec = SortedVec::new();

        // Insert a few values to build up state
        for _ in 0..3 {
            vec.insert(kani::any());
        }

        let target: u32 = kani::any();
        vec.insert(target);

        assert!(vec.contains(target), "Must find inserted value");
    }
}
```

## Pattern: Stubbing External Dependencies

Replace complex/external functions with symbolic models.

```rust
// Production code uses actual random
use rand::Rng;

pub fn generate_id() -> u64 {
    rand::thread_rng().gen()
}

pub fn unique_ids(count: usize) -> Vec<u64> {
    let mut ids = Vec::with_capacity(count);
    for _ in 0..count {
        ids.push(generate_id());
    }
    ids
}

#[cfg(kani)]
mod verification {
    use super::*;

    // Stub for random: returns symbolic value
    fn mock_gen() -> u64 {
        kani::any()
    }

    #[kani::proof]
    #[kani::unwind(4)]
    #[kani::stub(rand::Rng::gen, mock_gen)]
    fn verify_unique_ids_length() {
        let count: usize = kani::any();
        kani::assume(count <= 3);  // Bound for tractability

        let ids = unique_ids(count);

        assert!(ids.len() == count);
    }
}
```

## Pattern: Verifying Unsafe Code

Prove that unsafe blocks don't cause undefined behavior.

```rust
pub unsafe fn swap_unchecked(a: *mut u32, b: *mut u32) {
    let tmp = *a;
    *a = *b;
    *b = tmp;
}

pub fn safe_swap(a: &mut u32, b: &mut u32) {
    unsafe {
        swap_unchecked(a as *mut u32, b as *mut u32);
    }
}

#[cfg(kani)]
mod verification {
    use super::*;

    #[kani::proof]
    fn verify_safe_swap() {
        let mut a: u32 = kani::any();
        let mut b: u32 = kani::any();

        let orig_a = a;
        let orig_b = b;

        safe_swap(&mut a, &mut b);

        assert!(a == orig_b);
        assert!(b == orig_a);
    }

    #[kani::proof]
    fn verify_swap_different_locations() {
        let mut x: u32 = kani::any();
        let mut y: u32 = kani::any();

        // Kani automatically verifies no UB in this call
        safe_swap(&mut x, &mut y);
    }
}
```

## Pattern: Contract-Based Modular Verification

Verify components separately, compose with contracts.

```rust
#[cfg_attr(kani, kani::requires(b != 0))]
#[cfg_attr(kani, kani::ensures(|result: &u32| a % *result == 0 && b % *result == 0))]
#[cfg_attr(kani, kani::recursion)]
pub fn gcd(a: u32, b: u32) -> u32 {
    if b == 0 { a } else { gcd(b, a % b) }
}

#[cfg_attr(kani, kani::requires(denom != 0))]
pub fn reduce_fraction(number: u32, denom: u32) -> (u32, u32) {
    let d = gcd(number, denom);
    (number / d, denom / d)
}

#[cfg(kani)]
mod verification {
    use super::*;

    // First: verify gcd contract
    #[kani::proof_for_contract(gcd)]
    fn check_gcd_contract() {
        let a: u32 = kani::any();
        let b: u32 = kani::any();
        gcd(a, b);
    }

    // Then: use verified gcd contract when checking reduce_fraction
    #[kani::proof]
    #[kani::stub_verified(gcd)]
    fn verify_reduce_fraction() {
        let n: u32 = kani::any();
        let d: u32 = kani::any();
        kani::assume(d != 0);

        let (rn, rd) = reduce_fraction(n, d);

        // Reduced fraction should be equivalent
        assert!(n * rd == rn * d);
    }
}
```

## Anti-Pattern: Over-Constrained Harness

```rust
// BAD: This harness is vacuously true
#[kani::proof]
fn over_constrained() {
    let x: u32 = kani::any();
    kani::assume(x > 100);
    kani::assume(x < 50);  // Impossible!

    // Everything passes because no valid x exists
    assert!(false);  // This "passes" but is meaningless
}

// GOOD: Use cover! to detect over-constraining
#[kani::proof]
fn properly_constrained() {
    let x: u32 = kani::any();
    kani::assume(x > 10);
    kani::assume(x < 100);

    // Verify our assumptions are satisfiable
    kani::cover!(true, "Harness is reachable");

    assert!(x > 0);
}
```
