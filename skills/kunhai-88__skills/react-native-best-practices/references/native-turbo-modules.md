---
title: 高性能原生模块（Turbo Modules）
impact: HIGH
tags: turbo-modules, native, swift, kotlin, c++
---

# 高性能原生模块：Turbo Modules

用 Turbo Modules + 后台线程做重计算，避免阻塞 JS 线程。

## 错误（同步阻塞 JS）

```swift
@objc func heavyWork() -> NSNumber {
  Thread.sleep(forTimeInterval: 2)  // 阻塞 JS 2 秒
  return 42
}
```

## 正确（异步放后台）

**iOS (Swift)：**

```swift
@objc func heavyWork(
  resolve: @escaping RCTPromiseResolveBlock,
  reject: RCTPromiseRejectBlock
) {
  DispatchQueue.global().async {
    let result = self.compute()
    resolve(result)
  }
}
```

**Android (Kotlin)：**

```kotlin
private val moduleScope = CoroutineScope(Dispatchers.Default + SupervisorJob())

override fun heavyOperation(input: Double, promise: Promise?) {
  moduleScope.launch {
    val result = withContext(Dispatchers.Default) { expensiveComputation(input) }
    promise?.resolve(result)
  }
}

override fun invalidate() {
  super.invalidate()
  moduleScope.cancel()  // 防止泄漏
}
```

## 要点

- 同步方法保持 &lt;16ms，否则改为异步。
- 重活用 `DispatchQueue.global` / `Coroutines`，别堵 JS。
- 跨平台可共享 C++ Turbo Module，经 JSI 直连，无 JNI 开销。
- 记得 `invalidate` 时取消协程 / 任务，避免泄漏。

## 脚手架

```bash
npx create-react-native-library@latest my-library
# 选择 Turbo Module、语言等
```

参考：`native-threading-model`、`native-memory-patterns`。
