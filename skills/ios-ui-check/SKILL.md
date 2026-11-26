---
name: ios-ui-check
description: >-
  Audit or verify a native iOS or iPadOS interface in a running app (interaction states, Dynamic
  Type, VoiceOver, contrast) and triage Apple accessibility audits. Not for Swift implementation
  (write-swift), launch recipes (app-verifier), or web viewport fit (fit-surface).
compatibility: >-
  Needs Xcode, an iOS or iPadOS simulator or authorized device, and the project's test runner.
  Source-only review marks rendered, interaction, and VoiceOver checks unverified.
---

# iOS UI check

Use the project's Xcode toolchain and simulator or an authorized physical device. Record the checks that require unavailable hardware or access.

Start with one user journey and the project's design conventions. Identify the decision the interface must support and the state it must preserve. Use native controls and semantic styles by default. Try a new platform API when it materially improves that journey and has a fallback for the minimum deployment target.

## Verify the change

1. Read the deployment target, active SDK and runtime, existing launch and fixture recipe, and the changed views. Establish the initial behavior where it can be reproduced. A screenshot or build does not establish focus, actions, persistence, or spoken output.
2. Use the app's existing simulator and test entry points. Use synthetic data for screen capture. Drive controls by their accessibility labels or IDs and use a coordinate gesture for behavior that depends on a gesture, such as sheet dismissal. If a tap diagnostic reports a symbol or identifier instead of a label, query the element's actual label and value before changing its accessibility modifiers. For a tap near a scroll edge, check the row's frame against the visible content area. SwiftUI can report `isHittable` for a row under a translucent bar. Scroll the row fully into view and assert the resulting state.
3. Pick the relevant combinations of size, appearance, and state. Check default and largest supported accessibility text where layout changes. For themed or translucent views, verify the actual foreground and background in the rendered state. Include narrow windows, iPad, rotation, Increase Contrast or Reduce Motion when supported and materially affected. Sample states such as empty, loading, error, offline, and long content where the journey reaches them.
4. Preserve the unfiltered XCTest accessibility audit when the project has one. For each actionable warning, replay the same state, inspect the element and its frame, then test the underlying risk. For example, a clipping warning calls for reading the actual label and tapping it at the largest text size. A screenshot can support a visual result. A test that drives the action provides separate interaction evidence.
5. Check VoiceOver on a supported device when spoken behavior matters. Observe the actual focus order, announcement, applicable gestures, and return focus. XCTest queries and Accessibility Inspector can confirm semantics and layout but leave spoken behavior unverified. Record keyboard or external input behavior separately when relevant.

When you only have artifacts, tie each finding to its screen, source, and closest existing test. Mark actions you could not replay as unrun.

## Report evidence

Name the route, state, settings, source revision or manifest, device and OS, command and exit status, and raw receipt. Keep source findings, automated audit output, observed simulator behavior, and on-device assistive testing distinct. Label each result pass, fail, unavailable, or unrun. Record each warning with its original appearance, text size, and control state when known. Keep the original finding and state where you could or could not reproduce it.

For a scoring screen, a useful check is that the user can read the summary below the toolbar, choose a score, save, and reach feedback at the largest text size. Without a device VoiceOver run, the focus announcement remains unverified even if the UI test passes.

Use the existing launch recipe or the app-verifier skill when the deliverable is a launch record. Use write-swift for the implementation. Add a regression test when the issue can cause loss of data or break a user action and the test is the simplest reliable proof. Apply fixes only within the requested scope.

## References

- [Apple accessibility guidance](https://developer.apple.com/design/human-interface-guidelines/accessibility)
- [Apple accessibility audits](https://developer.apple.com/documentation/accessibility/performing-accessibility-audits-for-your-app)
- [Apple VoiceOver testing](https://developer.apple.com/documentation/uikit/supporting-voiceover-in-your-app)
- [Apple guidance on materials](https://developer.apple.com/design/human-interface-guidelines/materials) and [SwiftUI SDK updates](https://developer.apple.com/documentation/updates/swiftui)
- [SwiftUI Pro](https://github.com/twostraws/swiftui-agent-skill) and [iOS agentic audit skills](https://github.com/mwd1234/ios-agentic-skills) are external examples of source findings and audit playbooks. The procedure here is original.
