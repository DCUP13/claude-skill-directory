# Advanced Proptest Patterns

## State Machine Testing

Test stateful systems by generating sequences of operations:

```rust
use proptest::prelude::*;
use proptest_state_machine::{ReferenceStateMachine, StateMachineTest};

#[derive(Debug, Clone)]
enum Op {
    Push(i32),
    Pop,
    Clear,
}

struct StackStateMachine;

impl ReferenceStateMachine for StackStateMachine {
    type State = Vec<i32>;
    type Transition = Op;

    fn init_state() -> BoxedStrategy<Self::State> {
        Just(Vec::new()).boxed()
    }

    fn transitions(state: &Self::State) -> BoxedStrategy<Self::Transition> {
        if state.is_empty() {
            prop_oneof![
                any::<i32>().prop_map(Op::Push),
                Just(Op::Clear),
            ].boxed()
        } else {
            prop_oneof![
                any::<i32>().prop_map(Op::Push),
                Just(Op::Pop),
                Just(Op::Clear),
            ].boxed()
        }
    }

    fn apply(mut state: Self::State, transition: &Self::Transition) -> Self::State {
        match transition {
            Op::Push(x) => state.push(*x),
            Op::Pop => { state.pop(); }
            Op::Clear => state.clear(),
        }
        state
    }
}
```

## Async Testing

Use `proptest` with `tokio` or `async-std`:

```rust
use proptest::prelude::*;
use tokio::runtime::Runtime;

proptest! {
    #[test]
    fn async_test(input in any::<String>()) {
        let rt = Runtime::new().unwrap();
        rt.block_on(async {
            let result = async_function(&input).await;
            prop_assert!(result.is_ok());
            Ok(())
        })?;
    }
}

// Or with test-strategy crate for cleaner async support
#[test_strategy::proptest]
#[tokio::test]
async fn async_native(#[strategy(any::<String>())] input: String) {
    let result = async_function(&input).await;
    assert!(result.is_ok());
}
```

## no_std Support

Enable in Cargo.toml:

```toml
[dependencies]
proptest = { version = "1.0", default-features = false, features = ["alloc"] }
```

Limited strategies available without std:

```rust
#![no_std]
extern crate alloc;

use proptest::prelude::*;
use alloc::vec::Vec;

// Most numeric and collection strategies work
// String regex strategies require std
```

## Custom Strategy Implementation

Implement `Strategy` trait for full control:

```rust
use proptest::strategy::{Strategy, ValueTree, NewTree};
use proptest::test_runner::TestRunner;

#[derive(Debug, Clone)]
struct MyValueTree {
    current: i32,
    min: i32,
}

impl ValueTree for MyValueTree {
    type Value = i32;

    fn current(&self) -> i32 {
        self.current
    }

    fn simplify(&mut self) -> bool {
        if self.current > self.min {
            self.current -= 1;
            true
        } else {
            false
        }
    }

    fn complicate(&mut self) -> bool {
        // Optionally undo simplification
        false
    }
}

#[derive(Debug, Clone)]
struct MyStrategy {
    min: i32,
    max: i32,
}

impl Strategy for MyStrategy {
    type Tree = MyValueTree;
    type Value = i32;

    fn new_tree(&self, runner: &mut TestRunner) -> NewTree<Self> {
        let current = runner.rng().gen_range(self.min..self.max);
        Ok(MyValueTree { current, min: self.min })
    }
}
```

## Performance Tuning

### Reduce Test Cases for Slow Tests

```rust
proptest! {
    #![proptest_config(ProptestConfig::with_cases(50))]

    #[test]
    fn slow_test(x in expensive_strategy()) {
        // ...
    }
}
```

### Timeout Configuration

```rust
proptest! {
    #![proptest_config(ProptestConfig {
        timeout: 1000,  // milliseconds per test case
        .. ProptestConfig::default()
    })]

    #[test]
    fn may_hang(input in any::<Input>()) {
        potentially_slow_function(&input);
    }
}
```

### Fork Mode for Crash Recovery

```rust
proptest! {
    #![proptest_config(ProptestConfig {
        fork: true,  // Run each case in subprocess
        .. ProptestConfig::default()
    })]

    #[test]
    fn may_crash(input in any::<Input>()) {
        unsafe_ffi_function(&input);
    }
}
```

## Integration with Other Crates

### With arbitrary (for libfuzzer compatibility)

```rust
// Same Arbitrary impl works for both proptest and cargo-fuzz
#[derive(Debug, arbitrary::Arbitrary, proptest_derive::Arbitrary)]
struct FuzzInput {
    data: Vec<u8>,
    flag: bool,
}
```

### With quickcheck interop

```rust
use proptest_quickcheck_interop::quickcheck_strategy;

// Use a QuickCheck Arbitrary as a proptest Strategy
proptest! {
    #[test]
    fn test_qc_type(x in quickcheck_strategy::<QuickCheckType>()) {
        // ...
    }
}
```

## Debugging Strategies

### Print Generated Values

```rust
proptest! {
    #[test]
    fn debug_values(x in any::<MyType>()) {
        dbg!(&x);  // Will print during test execution
        prop_assert!(validate(&x));
    }
}
```

### Reproduce Specific Failure

```rust
// From failure persistence file or test output
proptest! {
    #[test]
    fn reproduce_failure(
        // Manually set specific seed
        #[strategy(proptest::strategy::LazyJust::new(|| specific_value()))]
        x: MyType
    ) {
        // Debug the specific failure
    }
}
```

### Verbose Mode

```bash
PROPTEST_VERBOSE=1 cargo test
```

## Common Pitfalls

### Infinite Recursion in Arbitrary

```rust
// BAD: Infinite recursion
#[derive(Arbitrary)]
struct Tree {
    children: Vec<Tree>,  // Will try to generate infinitely
}

// GOOD: Use prop_recursive
fn arb_tree() -> impl Strategy<Value = Tree> {
    Just(Tree { children: vec![] })
        .prop_recursive(8, 256, 10, |inner| {
            collection::vec(inner, 0..5)
                .prop_map(|children| Tree { children })
        })
}
```

### Non-deterministic Strategies

```rust
// BAD: Random outside proptest control
fn bad_strategy() -> impl Strategy<Value = i32> {
    Just(rand::random::<i32>())  // Different each time!
}

// GOOD: Use proptest's RNG
fn good_strategy() -> impl Strategy<Value = i32> {
    any::<i32>()
}
```

### Excessive Filtering

```rust
// BAD: 99% rejection rate
fn primes() -> impl Strategy<Value = u32> {
    (2..1000u32).prop_filter("prime", |n| is_prime(*n))
}

// BETTER: Generate primes directly
fn primes_better() -> impl Strategy<Value = u32> {
    prop::sample::select(vec![2, 3, 5, 7, 11, 13, /* ... */])
}
```
