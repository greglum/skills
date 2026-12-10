# macOS SwiftUI + WKWebView 3D hybrid bridge

Load this reference when embedding a Three.js / WebGL / WebGPU web scene inside a native macOS
SwiftUI or AppKit application (including menu-bar popovers and desktop control shells). Coordinate
Swift actor/concurrency rules with `write-swift` and cold-launch measurements with
`half-bounce-launch`.

## 1. Bundle serving (`WKURLSchemeHandler`)

- **No network or `file://` CORS hacks:** serve the local ES-module web engine via a custom
  `WKURLSchemeHandler` (e.g., `app-asset://`) bound strictly to a dedicated bundle subdirectory.
- **Strict path confinement:** canonicalize requested paths (`standardizedFileURL`), verify
  prefix containment inside the allowed asset root, and reject `..` traversal or absolute path
  escapes before reading bytes.
- **Explicit MIME table:** map `.html`, `.js`, `.mjs`, `.css`, `.json`, `.wasm`, `.glb`, `.hdr`,
  `.png`, `.jpg`, `.webp`, and `.woff2` explicitly so ES module `<script type="importmap">` and
  binary GLB/WASM fetches succeed cleanly in WebKit.
- **Match clear background:** configure the `WKWebView` background (`drawsBackground = false` when
  needed) and underlying SwiftUI container color to match the web canvas clear color so window
  resizes and initial load never flash white.

## 2. Bidirectional Swift <-> JS bridge contract

- **Single source-of-truth contract:** store committed application state on the Swift side and
  define one typed JSON schema for host-to-web commands (`setState`, `select`, `focus`,
  `setTimeOfDay`, `setActive`, `resize`) and web-to-host events (`ready`, `select`, `adjust`,
  `toggle`, `error`).
- **Handshake, replay, and stale-ready isolation:**
  1. Generate a fresh per-load session token/nonce on navigation.
  2. Ignore incoming `ready` messages carrying a stale nonce from an earlier load.
  3. On valid `ready`, push a full committed state snapshot to JS (`duration: 0` initial settle).
  4. Handle `webViewWebContentProcessDidTerminate`: reload the bundle cleanly, rotate the nonce,
     and replay committed Swift state once the new `ready` arrives.
- **Zero wasted GPU in background:** listen to `NSApplication.willResignActiveNotification`, window
  occlusion/miniaturization, and menu-bar popover close events to send `setActive(false)` so the
  3D engine halts `requestAnimationFrame` and timers immediately. Keep resize notifications
  debounced before forwarding layout changes.
- **Hardware & device honesty ("never pretend"):** keep demo/preview data loadable when offline or
  without physical hardware, and when controlling real LAN devices (lights, speakers, HomeKit),
  show `pending` until the hardware confirms or return an explicit `offline`/`unavailable` state.
  Never silently flip device UI state optimistically when the underlying device call fails. Record
  sanitized real hardware responses as fixture tests.

## 3. Native WebKit verification checklist

Separate Chromium browser verification from native macOS verification:
1. Cold offline bundle launch with no localhost dev server running (`WKURLSchemeHandler` loads all
   ES modules, textures, and GLBs with zero console errors).
2. Host-state snapshot replay after simulated `ready` and WebContent process termination.
3. Path-traversal rejection (`../` requests denied cleanly by `WKURLSchemeHandler`).
4. Idle GPU and frame activity (`0` frames/sec after settle and when window/popover closes).
5. Keyboard focus, responder handoff between SwiftUI controls and `<canvas>`, and window resize
   without WebGL context loss or background flash.
