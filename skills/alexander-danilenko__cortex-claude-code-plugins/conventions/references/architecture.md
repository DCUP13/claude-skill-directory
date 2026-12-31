# Package layout and layering

Read this when you create a package, decide where code belongs, add an external system, or set up the import rule.

## Layout

A service that has reached all three stages of "Grow structure" looks like this:

```text
cmd/shop/main.go        run(): load config, build adapters, build services, start the server
internal/
  order/                domain: Order, its rules, Service, the interfaces Service needs
  billing/              domain: another concept, same shape
  postgres/             adapter: OrderStore and other types backed by the database
  stripe/               adapter: the payment client
  httpapi/              adapter: handlers, request and response structs, routing
  config/               reads flags, environment and files into one Config struct
```

A program with one binary may keep `main.go` at the module root instead of `cmd/<name>/`.

## The dependency rule

```text
main  →  adapters (postgres, stripe, httpapi)  →  domain (order, billing)
```

- **Domain packages** import the standard library's pure packages and each other. They do not import `database/sql`, `net/http`, `os`, `os/exec`, an SDK, or any adapter.
- **Adapters** import the domain packages whose types they store, send or serve. One adapter does not import another.
- **`main`** imports everything and is the only place that does.

The test that keeps this honest: every domain package can be unit-tested with no network, no database and no files.

Enforce it with `depguard`, so a violation fails the lint instead of waiting for a reviewer. The rule is already in `assets/golangci.yml` (see [safeguards.md](safeguards.md)); it looks like this:

```yaml
linters:
  settings:
    depguard:
      rules:
        domain:
          files:
            - "**/internal/order/**"
            - "**/internal/billing/**"
          deny:
            - {
                pkg: database/sql,
                desc: "domain packages do no I/O; declare an interface and implement it in an adapter",
              }
            - {
                pkg: net/http,
                desc: "domain packages do no I/O; declare an interface and implement it in an adapter",
              }
            - { pkg: os, desc: "domain packages do no I/O" }
            - {
                pkg: example.com/shop/internal/postgres,
                desc: "the domain must not know its adapters",
              }
            - {
                pkg: example.com/shop/internal/stripe,
                desc: "the domain must not know its adapters",
              }
            - {
                pkg: example.com/shop/internal/httpapi,
                desc: "the domain must not know its adapters",
              }
```

Add each new domain package to `files` and each new adapter to `deny` in the same change that creates it.

## Where code belongs

| You are adding | Put it in |
| --- | --- |
| A rule about one concept | a method on that concept's type |
| A rule that spans several values | a function in the domain package that takes them |
| A use case | a method on the domain package's `Service` |
| A flow across two domains | the package that owns the outcome; a package named for the flow (`checkout`) once it has its own rules |
| A call to an external system | an interface in the package that makes the call, a type in the adapter package, one line in `main` |
| A request, response or row struct | the adapter that speaks that format, with a function converting it to and from the domain type |
| A helper used by one package | that package, unexported |
| A helper used by several | a small package named for what it does (`slug`, `retry`), never `utils` |

When one domain package needs something from another, it declares a small interface for that need instead of importing the other package's `Service`. That keeps the two testable apart and stops an import cycle before the compiler reports it.

## Adapters

- One package per external system or protocol. Its exported types are named for what they are there: `postgres.OrderStore`, `stripe.Client`, `httpapi.Server`.
- An adapter translates in both directions: its own shapes to domain types, its own errors to domain errors (`sql.ErrNoRows` becomes `order.ErrNotFound`).
- A stored value is rebuilt through a domain function that trusts stored data (`order.Restore(id, items, status)`), separate from `New`, which validates new input.
- An HTTP handler decodes the request, calls one service method, and encodes the result or maps the error to a status code. No rules in handlers.

## Wiring in `main`

```go
func run(args []string, stdout, stderr io.Writer) error {
 ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
 defer stop()

 cfg, err := config.Load(args)
 if err != nil {
  return err
 }

 db, err := sql.Open("pgx", cfg.DatabaseURL)
 if err != nil {
  return fmt.Errorf("open database: %w", err)
 }
 defer db.Close()

 // The no-op notifier keeps order.Service free of nil checks when email is off.
 var notifier order.Notifier = order.NopNotifier{}
 if cfg.Email.Enabled {
  notifier = smtp.NewNotifier(cfg.Email.Host, cfg.Email.From)
 }

 orders := order.NewService(postgres.NewOrderStore(db), stripe.NewClient(cfg.StripeKey), notifier)

 return httpapi.NewServer(orders, slog.New(slog.NewJSONHandler(stderr, nil))).ListenAndServe(ctx, cfg.Addr)
}
```

Every choice between implementations is an `if` here, in the open. When `run` grows past a screen, split it into unexported functions in the same package; a DI library replaces a page of plain calls with reflection or generated code.

## Documentation

- **Package doc comment**: each package opens with `// Package order ...` saying what it is for and what it must not know; in `doc.go` when it runs past a few lines. `go doc` then answers "where does this live" without a separate index file.
- **`ARCHITECTURE.md`**, when the project keeps one: the dependency rule, which adapter implements which interface, the main runtime flow, and a row for each structural decision with the options rejected. Update it in the change that alters the structure.
