# Scarlett Android APK

Android-native starter port of the Scarlett / Paradox simulator. The original Python/Tkinter desktop interface remains in the repository; Android UI lives in `android/app`.

## Build locally

Requirements: JDK 17, Android SDK (platform 35 + build tools), Gradle 8.9.

```bash
cd android
gradle assembleDebug
```

APK output: `app/build/outputs/apk/debug/app-debug.apk`.

## Build using GitHub Actions

Push changes to `android/**` on `main`, or manually run **Build Scarlett APK** in the repository Actions tab. On successful run, download the `Scarlett-debug-apk` artifact.

This is a debug APK; Android will ask to allow installation from the source you use. Current Android UI provides simulator controls, mission journal, node status and manual telemetry entry. The UI port is an initial implementation, not a feature-complete port of every desktop behavior.
