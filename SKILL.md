---
name: ms-rust
description: Apply Microsoft’s Pragmatic Rust Guidelines when implementing or reviewing Rust, documenting Rust-facing public APIs, or changing relevant Cargo or workspace configuration.
---

# Microsoft Pragmatic Rust Guidelines

<!-- The Pragmatic Rust Guidelines are copyrighted (c) by Microsoft Corporation and licensed under the MIT license. -->

Use this skill for in-scope Rust implementation and review work, Rust-facing API documentation, and relevant Cargo or workspace changes. It is not needed for Rust-adjacent discussion that does not change or assess Rust work.

## Workflow

1. Inspect the repository's existing conventions and the requested scope.
2. Read the [Universal guide](references/11_universal_guidelines.md), then read only the topical guides relevant to the task below.
3. Make the scoped change or review, respecting applicable repository conventions and guidance.
4. Run the relevant validation already provided by the repository, or explain why none applies.
5. Report the guidance consulted and any justified exceptions. Do not add source-code compliance or attestation comments.

## Topical guide routing

- [AI Guidelines](references/01_ai_guidelines.md) — AI-assisted development, APIs intended to be easy for agents to use, or agent-facing examples and documentation.
- [Application Guidelines](references/02_application_guidelines.md) — Applications, CLIs, desktop software, application error handling, or application-specific runtime choices.
- [Correctness Guidelines](references/03_correctness_guidelines.md) — Correctness-sensitive behavior, parsing, invariants, error handling, concurrency, edge cases, unsafe code, or soundness.
- [Documentation](references/04_documentation.md) — Rust-facing API docs, doc comments, crate or module documentation, examples, or documentation structure.
- [FFI Guidelines](references/05_ffi_guidelines.md) — FFI boundaries, dynamic libraries, ABI concerns, or data shared across Rust compilation artifacts.
- [Macros Guidelines](references/07_macros_guidelines.md) — Declarative or procedural macros, macro APIs, macro hygiene, or macro diagnostics.
- [Performance Guidelines](references/08_performance_guidelines.md) — Measured performance work, allocation or memory behavior, throughput, latency, or async scheduling.
- [Project Guidelines](references/09_project_guidelines.md) — Cargo manifests, workspace layout, package boundaries, repository structure, or project configuration.
- [Libraries / Building Guidelines](references/12_libraries_building_guidelines.md) — Reusable libraries, Cargo features, platform support, or native -sys crates.
- [Libraries / Interoperability Guidelines](references/13_libraries_interoperability_guidelines.md) — Public library types, dependencies exposed in APIs, Send/Sync, or native-handle escape hatches.
- [Libraries / Resilience Guidelines](references/14_libraries_resilience_guidelines.md) — Testability, I/O abstraction, global state, feature-gated test utilities, or library resilience.
- [Libraries / UX Guidelines](references/15_libraries_ux_guidelines.md) — Ergonomic library APIs, error types, runtime abstractions, traits, or crate organization.
