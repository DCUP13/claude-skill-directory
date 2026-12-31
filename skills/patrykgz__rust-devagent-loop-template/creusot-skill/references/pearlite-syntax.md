# Pearlite Syntax Reference

Pearlite is Creusot's specification language - a pure, total, immutable fragment of Rust extended with logical constructs.

## Syntax Elements

### Basic Rust Expressions (Allowed in Pearlite)
- Variables, literals, let bindings
- if-else, match expressions
- Function calls, type constructors
- Tuples, structs, enums, projections
- Primitive casts, dereferencing
- Binary/unary operators

### Logical Extensions

```rust
// Use pearlite!{} macro for extended syntax
pearlite! {
    // Quantifiers
    forall<x: Int, y: Int> x + y == y + x
    exists<x: Int> x > 0 && x < 10

    // Implication
    P ==> Q

    // Logical equality (deep equality)
    a == b
}
```

### The View Operator `@`

Converts Rust types to logical models:

| Rust Type | Model Type | Notes |
|-----------|-----------|-------|
| `i8..i128`, `u8..u128` | `Int` | Unbounded integers |
| `Vec<T>` | `Seq<T@>` | Sequence of views |
| `[T]`, `[T; N]` | `Seq<T@>` | Slice/array to sequence |
| `&T` | `T@` | Dereference + view |
| `Option<T>` | `Option<T@>` | Option of view |
| Custom | Implement `View` trait | User-defined |

### Final Operator `^`

The prophecy operator accesses the final value of a mutable borrow:

```rust
// In contract: specify what value will be at end of borrow lifetime
#[ensures(^x == *x + delta)]
fn add_to(x: &mut i32, delta: i32) {
    *x += delta;
}

// For nested borrows
#[ensures(^*x == **x + 1)]  // Final of inner borrow
fn increment_nested(x: &mut &mut i32) {
    **x += 1;
}
```

### Prophetic Functions

Functions using `^` must be marked prophetic:

```rust
#[predicate(prophetic)]
fn will_increase(x: &mut i32) -> bool {
    pearlite! { ^x > *x }
}
```

## Function Annotations

### #[logic]

Pure logical functions (not executable):

```rust
#[logic]
fn factorial(n: Int) -> Int {
    if n <= 0 { 1 }
    else { n * factorial(n - 1) }
}
```

### #[predicate]

Logical functions returning bool:

```rust
#[predicate]
fn is_positive(x: Int) -> bool {
    x > 0
}
```

### #[ghost]

Ghost functions can use ghost state:

```rust
#[ghost]
fn count_zeros(s: Seq<i32>) -> Int {
    // Ghost computation
}
```

### Visibility: #[open]

Control logical visibility:

```rust
#[open]           // Body visible externally (default for logic)
#[open(self)]     // Private
#[open(crate)]    // Crate-visible
```

## Proof Constructs

### proof_assert!

Assertions checked during proof (not runtime):

```rust
proof_assert!(x@ >= 0);
proof_assert!(forall<i: Int> 0 <= i && i < v@.len() ==> v@[i] >= 0);
```

### snapshot!

Capture immutable snapshot of current value:

```rust
let old_x = snapshot!(x);
// ... modify x ...
proof_assert!(*old_x < x@);
```

### ghost!

Execute ghost code (erased at runtime):

```rust
let original = ghost!(v.clone());
#[invariant(v@.permutation_of(original@))]
```

## Lemmas

Prove reusable lemmas by providing contracts on `()` logic functions:

```rust
#[logic]
#[requires(n@ >= 0)]
#[ensures(sum_to(n@) == n@ * (n@ + 1) / 2)]
#[variant(n)]
fn sum_lemma(n: u64) {
    if n > 0 {
        sum_lemma(n - 1);  // Inductive call
    }
}
```

## Seq<T> Operations

```rust
s.len()           // Length (Int)
s[i]              // Index (i: Int)
s.get(i)          // Option<T>
s.set(i, v)       // New seq with s[i] = v
s.push(v)         // Append element
s.concat(other)   // Concatenate
s.subsequence(a, b)  // Slice [a, b)
s.tail()          // All but first
s.reverse()       // Reversed
Seq::EMPTY        // Empty sequence
```

## Common Specification Patterns

### Array/Vec Bounds

```rust
#[requires(i@ < arr@.len())]
#[ensures(result@ == arr@[i@])]
```

### Preservation

```rust
#[ensures((^v)@.len() == v@.len())]  // Length unchanged
#[ensures(forall<i: Int> 0 <= i && i < v@.len() && i != idx@
    ==> (^v)@[i] == v@[i])]  // Other elements unchanged
```

### Sortedness

```rust
#[predicate]
fn sorted(s: Seq<i32>) -> bool {
    pearlite! {
        forall<i: Int, j: Int> 0 <= i && i < j && j < s.len()
            ==> s[i] <= s[j]
    }
}
```

### Permutation

```rust
#[ensures((^v)@.permutation_of(v@))]  // Uses creusot_contracts permutation
```

### All Elements Satisfy Property

```rust
#[predicate]
fn all_positive(s: Seq<i32>) -> bool {
    pearlite! {
        forall<i: Int> 0 <= i && i < s.len() ==> s[i] > 0
    }
}
```

## Traits in Specifications

### Ord Trait

Creusot provides specifications for Ord:

```rust
#[requires(T: Ord)]  // Can use comparison in specs
fn sort<T: Ord>(v: &mut Vec<T>) { ... }
```

### Custom Trait Laws

```rust
trait MyTrait {
    #[law]
    #[ensures(self.property())]
    fn trait_law(&self);
}
```

## Iterator Patterns

For `for` loops, use `produced`:

```rust
#[invariant(sum@ == produced.iter().sum())]
for x in iter {
    sum += x;
}
```

`produced` is a `Seq` of all elements yielded so far.

## Troubleshooting

### "Maybe your version of creusot-std is wrong?"
Add to Cargo.toml:
```toml
[patch.crates-io]
creusot-std = { path = "/path/to/creusot-std" }
```

### SMT Timeout
- Simplify formulas (avoid division, use multiplication)
- Add intermediate `proof_assert!` statements
- Break complex lemmas into smaller ones
- Use `#[variant]` for recursive functions

### Invariant Not Strong Enough
The invariant combined with `!(loop_condition)` must imply the postcondition. Check:
- All modified variables have clauses
- Bounds are specified
- Properties needed for post are maintained
