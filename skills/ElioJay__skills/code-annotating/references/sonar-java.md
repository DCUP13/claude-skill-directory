# Sonar Java Annotation Reference

Use this checklist together with `references/alibaba-java.md` when annotating or reviewing Java. It is a curated subset of Sonar Java rules that overlaps with comments, contracts, and readability. All findings are report-only signals: never change code to fix them.

## Comment and Documentation Rules

| Rule | Rule name | Report signal |
|---|---|---|
| S125 | Sections of code should not be commented out | commented-out code kept as documentation; report it, delete only when explicitly authorized |
| S1135 | Track uses of "TODO" tags | TODO/FIXME without owner, context, or linked issue |
| S1186 | Methods should not be empty | empty or abstract method without Javadoc stating its contract or why the body is empty |

## Contract and Structure Rules

| Rule | Rule name | Report signal |
|---|---|---|
| S1172 | Unused method parameters should be removed | parameter never read in the method body |
| S1481 | Unused local variables should be removed | local variable assigned but never read |
| S1068 | Unused "private" fields should be removed | private field never read |
| S107 | Methods should not have too many parameters | parameter list long enough to hide the call contract |
| S138 | Methods should not have too many lines | method long enough that the flow cannot be followed in one screen |
| S3776 | Cognitive Complexity of methods should not be too high | nested branches or loops that make the method hard to annotate accurately |

## Exception Rules

| Rule | Rule name | Report signal |
|---|---|---|
| S112 | Generic exceptions should never be thrown | `Exception` / `Throwable` / `RuntimeException` thrown directly |
| S1166 | Exception handlers should preserve the original exceptions | catch block loses the cause or stack trace |
| S2139 | Exceptions should be either logged or rethrown but not both | catch block logs and rethrows the same exception |

## Naming and Duplication Rules

| Rule | Rule name | Report signal |
|---|---|---|
| S100 | Method names should comply with a naming convention | method name that does not follow the project convention |
| S115 | Constants should be named with all capital letters | constant not in upper snake case |
| S1192 | String literals should not be duplicated | the same literal repeated across branches |

## Reporting

- Cite rule number, file, and symbol (e.g. `S1172 — FooService#save (vo)`).
- Group signals by rule number in the final report.
- Report only: do not rename, delete, rethrow, or refactor to fix a Sonar signal; note it for the user.
- When the same issue maps to both an Alibaba rule and a Sonar rule, list it once under Alibaba and reference the Sonar rule number.
