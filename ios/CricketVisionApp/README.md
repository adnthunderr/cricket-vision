iOS client (SwiftUI)
=====================

This folder contains example SwiftUI source files demonstrating how to pick/record a video and upload it to the backend.

Integration
-
1. Create a new Xcode project (App) or add these files to an existing app target.
2. Copy `ContentView.swift`, `VideoPicker.swift`, and `NetworkManager.swift` into your target.
3. Update `NetworkManager.backendURL` to point to your backend IP/hostname (for iOS Simulator using backend on the same machine, use `http://127.0.0.1:5000` or Android emulator uses `10.0.2.2`).
4. Ensure your app's `Info.plist` allows network access for HTTP if you're using plain `http://` (App Transport Security Settings) or use `https` in production.

Limitations
-
- The sample uses the photo library picker for video selection. To record video inline you can change `sourceType` to `.camera` and request camera permissions.
- The simulator may not support camera recording; test uploads using existing videos or run on a device.
