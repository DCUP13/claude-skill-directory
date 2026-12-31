# Deno to Bun API Mapping Reference

Complete mapping of Deno APIs to their Bun/Node.js equivalents.

## File System APIs

| Deno API | Bun/Node.js Equivalent | Notes |
|----------|------------------------|-------|
| `Deno.readTextFile(path)` | `await Bun.file(path).text()` | Bun's file API is simpler |
| `Deno.readFile(path)` | `await Bun.file(path).arrayBuffer()` | Returns ArrayBuffer |
| `Deno.writeTextFile(path, data)` | `await Bun.write(path, data)` | Bun auto-detects type |
| `Deno.writeFile(path, data)` | `await Bun.write(path, data)` | Works with Uint8Array |
| `Deno.open(path)` | `Bun.file(path)` | Different API paradigm |
| `Deno.readDir(path)` | `import { readdir } from "fs/promises"; readdir(path)` | Use Node.js fs module |
| `Deno.mkdir(path)` | `import { mkdir } from "fs/promises"; mkdir(path)` | Use Node.js fs module |
| `Deno.remove(path)` | `import { unlink } from "fs/promises"; unlink(path)` | Use Node.js fs module |
| `Deno.stat(path)` | `import { stat } from "fs/promises"; stat(path)` | Use Node.js fs module |
| `Deno.cwd()` | `process.cwd()` | Node.js compatible |
| `Deno.chdir(path)` | `process.chdir(path)` | Node.js compatible |

### File Reading Examples

**Deno:**
```typescript
const text = await Deno.readTextFile("file.txt");
const bytes = await Deno.readFile("file.txt");
const json = JSON.parse(await Deno.readTextFile("data.json"));
```

**Bun:**
```typescript
const text = await Bun.file("file.txt").text();
const bytes = await Bun.file("file.txt").arrayBuffer();
const json = await Bun.file("data.json").json();
```

## HTTP Server APIs

| Deno API | Bun Equivalent | Notes |
|----------|----------------|-------|
| `Deno.serve(handler)` | `Bun.serve({ fetch: handler })` | Similar API |
| `Deno.serve({ port }, handler)` | `Bun.serve({ port, fetch: handler })` | Same port option |
| `Deno.serveHttp(conn)` | Use `Bun.serve()` | Different model |

### Server Examples

**Deno:**
```typescript
Deno.serve({ port: 3000 }, (req) => {
  return new Response("Hello World");
});
```

**Bun:**
```typescript
Bun.serve({
  port: 3000,
  fetch(req) {
    return new Response("Hello World");
  },
});
```

## Environment Variables

| Deno API | Bun/Node.js Equivalent | Notes |
|----------|------------------------|-------|
| `Deno.env.get(key)` | `process.env[key]` | Node.js compatible |
| `Deno.env.set(key, value)` | `process.env[key] = value` | Runtime only |
| `Deno.env.delete(key)` | `delete process.env[key]` | Runtime only |
| `Deno.env.has(key)` | `key in process.env` | Check existence |
| `Deno.env.toObject()` | `process.env` | Already an object |

## Process APIs

| Deno API | Bun/Node.js Equivalent | Notes |
|----------|------------------------|-------|
| `Deno.exit(code)` | `process.exit(code)` | Identical behavior |
| `Deno.args` | `process.argv.slice(2)` | Node.js adds node + script path |
| `Deno.pid` | `process.pid` | Process ID |
| `Deno.ppid` | `process.ppid` | Parent process ID |
| `Deno.memoryUsage()` | `process.memoryUsage()` | Memory stats |

## Command Execution

| Deno API | Bun Equivalent | Notes |
|----------|----------------|-------|
| `new Deno.Command(cmd, { args })` | `import { $ } from "bun"; $\`cmd args\`` | Bun's shell API |
| `command.output()` | `await $\`cmd\`.text()` | Get output |
| `command.spawn()` | Use Node.js `child_process` | For streaming |

### Command Examples

**Deno:**
```typescript
const command = new Deno.Command("ls", {
  args: ["-la"],
});

const { code, stdout, stderr } = await command.output();
const output = new TextDecoder().decode(stdout);
```

**Bun:**
```typescript
import { $ } from "bun";

const output = await $`ls -la`.text();
```

## Network APIs

| Deno API | Bun/Web Standard Equivalent | Notes |
|----------|----------------------------|-------|
| `fetch(url)` | `fetch(url)` | Standard Web API |
| `Deno.connect({ hostname, port })` | Use Node.js `net` module | Low-level TCP |
| `Deno.listen({ port })` | Use `Bun.serve()` or Node.js `net` | HTTP or TCP |

## Testing APIs

| Deno API | Bun Equivalent | Notes |
|----------|----------------|-------|
| `Deno.test(name, fn)` | `import { test } from "bun:test"; test(name, fn)` | Similar API |
| `Deno.test({ name, fn })` | `test(name, fn)` | Simpler in Bun |
| `assertEquals(a, b)` | `expect(a).toBe(b)` | Jest-style |
| `assert(condition)` | `expect(condition).toBe(true)` | Jest-style |
| `assertThrows(fn)` | `expect(fn).toThrow()` | Jest-style |

### Testing Examples

**Deno:**
```typescript
import { assertEquals } from "https://deno.land/std/testing/asserts.ts";

Deno.test("addition", () => {
  assertEquals(1 + 1, 2);
});
```

**Bun:**
```typescript
import { test, expect } from "bun:test";

test("addition", () => {
  expect(1 + 1).toBe(2);
});
```

## Crypto APIs

| Deno API | Web/Node.js Equivalent | Notes |
|----------|------------------------|-------|
| `crypto.randomUUID()` | `crypto.randomUUID()` | Standard Web API |
| `crypto.getRandomValues(arr)` | `crypto.getRandomValues(arr)` | Standard Web API |
| `crypto.subtle.*` | `crypto.subtle.*` | Standard Web Crypto API |

## Encoding/Decoding

| Deno API | JavaScript Equivalent | Notes |
|----------|----------------------|-------|
| `new TextEncoder().encode(str)` | `new TextEncoder().encode(str)` | Standard API |
| `new TextDecoder().decode(bytes)` | `new TextDecoder().decode(bytes)` | Standard API |
| `atob(str)` | `atob(str)` | Standard API |
| `btoa(str)` | `btoa(str)` | Standard API |

## Timers

| Deno API | JavaScript Equivalent | Notes |
|----------|----------------------|-------|
| `setTimeout(fn, ms)` | `setTimeout(fn, ms)` | Standard API |
| `setInterval(fn, ms)` | `setInterval(fn, ms)` | Standard API |
| `clearTimeout(id)` | `clearTimeout(id)` | Standard API |
| `clearInterval(id)` | `clearInterval(id)` | Standard API |

## Standard Library Replacements

Deno's standard library must be replaced with npm packages or Node.js modules.

### Path Manipulation

**Deno:**
```typescript
import { join, dirname } from "https://deno.land/std/path/mod.ts";
```

**Bun:**
```typescript
import { join, dirname } from "path";
```

### HTTP Framework

**Deno (Oak):**
```typescript
import { Application } from "https://deno.land/x/oak/mod.ts";

const app = new Application();
app.use((ctx) => {
  ctx.response.body = "Hello";
});
```

**Bun (Hono):**
```typescript
import { Hono } from "hono";

const app = new Hono();
app.get("/", (c) => c.text("Hello"));
```

### UUID Generation

**Deno:**
```typescript
import { v4 } from "https://deno.land/std/uuid/mod.ts";
const id = v4.generate();
```

**Bun:**
```typescript
const id = crypto.randomUUID();
// or
import { randomUUID } from "crypto";
const id = randomUUID();
```

## APIs with No Direct Equivalent

Some Deno APIs don't have direct equivalents and require different approaches:

| Deno API | Alternative in Bun | Notes |
|----------|-------------------|-------|
| `Deno.permissions.*` | No equivalent | Bun has no permission system |
| `Deno.upgradeWebSocket()` | Use `Bun.serve({ websocket })` | Different API |
| `Deno.bench()` | Use benchmarking libraries | Not built-in |
| `Deno.inspect()` | `console.log()` or `util.inspect()` | Different formatting |

## Resources

- [Bun File API](https://bun.sh/docs/api/file-io)
- [Bun Server API](https://bun.sh/docs/api/http)
- [Bun Shell API](https://bun.sh/docs/runtime/shell)
- [Bun Test Runner](https://bun.sh/docs/cli/test)
- [Node.js fs Module](https://nodejs.org/api/fs.html)
