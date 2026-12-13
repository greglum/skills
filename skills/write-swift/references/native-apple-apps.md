# Native Apple apps

## Bind the capability to its owner

- Inspect the selected SDK and Xcode scheme, target, entitlements, bundle identifiers and run destination. Trace a generated project's configuration to its source. For an app and an extension, inspect both products, including the embedded extension and the entitlements of the signed binaries when a signed build is available. An App Group requires matching enabled membership and the right container identifier at runtime. [Configuring App Groups](https://developer.apple.com/documentation/xcode/configuring-app-groups)
- An iOS custom keyboard cannot use the microphone directly. Keep capture and any speech model in the containing app. If the keyboard must write to the shared App Group, check Full Access separately from microphone permission. Keep basic keyboard input usable with Full Access off. Expect the system keyboard in secure fields or hosts that disable extensions. [Keyboard open access](https://developer.apple.com/documentation/uikit/configuring-open-access-for-a-custom-keyboard) · [Custom keyboards](https://developer.apple.com/documentation/uikit/configuring-a-custom-keyboard-interface)
- For background recording, design an explicit, visible session with an end action. Confirm the selected audio category and any necessary background mode. Handle interruptions and route loss, release audio when the session ends, and expire stale extension requests and results. Check the current SDK for the appropriate interruption API. A background mode declaration alone gives no evidence that an idle capture session can be resumed by an extension. [Recording category](https://developer.apple.com/documentation/avfaudio/avaudiosession/category-swift.struct/record) · [Audio interruptions](https://developer.apple.com/documentation/avfaudio/handling-audio-interruptions)
- For SpeechAnalyzer, check the transcriber and locale at runtime, then prepare required assets before starting capture. Exercise the installed-asset path and the first-download failure path where supported. A fixture using recorded audio can prove recognition and finalization independently of microphone permissions. [SpeechAnalyzer sample](https://developer.apple.com/documentation/speech/bringing-advanced-speech-to-text-capabilities-to-your-app)
- For macOS insertion into other apps, check the running process's Accessibility trust and treat missing attributes as an expected host difference. If recording spans a suspension, revalidate the destination before editing. Test both successful insertion and safe recovery after changing the destination. For a synthesized paste, verify whether the target really received the text before claiming success. [Accessibility element APIs](https://developer.apple.com/documentation/applicationservices/axuielement_h)
- When the feature promises on-device handling, check clipboard export separately from inference. Use the platform’s device-local pasteboard option when copying to the general pasteboard. Treat data retention by the receiving app as outside the dictation app’s control. [macOS currentHostOnly](https://developer.apple.com/documentation/appkit/nspasteboard/contentsoptions/currenthostonly) · [iOS localOnly](https://developer.apple.com/documentation/uikit/uipasteboard/optionskey/localonly)

## Match the check to the claim

| Evidence | Check |
| --- | --- |
| Build or packaging | Build each affected scheme for the applicable destination. Inspect the embedded extension, resolved settings or built entitlements when the claim requires them. |
| Native UI | Launch the product and exercise its relevant states. A simulator can cover layout, setup and extension UI. |
| Runtime capability | Use a signed physical device for microphone routing, lock and background behavior, keyboard Full Access/App Group exchange, and interruptions. Use the actual macOS host app for Accessibility and insertion. Use synthetic input. |

Record the SDK, destination class and observed result. If a device or profile is missing,
identify the missing lane and finish the independent checks. Apple distinguishes simulator
and real-device behavior in its [run destination guide](https://developer.apple.com/documentation/xcode/running-your-app-on-simulated-or-physical-devices).

Apple documentation checked December 5, 2026. Recheck when the deployment target, selected SDK,
signing configuration, extension policy, or capture API changes.
