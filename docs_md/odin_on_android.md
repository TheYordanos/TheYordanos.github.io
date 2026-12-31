---
title: Getting started
description: The bare minimum for an Android app in Odin, from window and input to drawing, audio, building and debugging.
project: Odin on Android
order: 1
version: dev-2026-12a
updated: 2026-12-31
---

You can write an Android app in Odin without any Java, Gradle or Android Studio project. You need one `.odin` file, one XML manifest and two commands.

This page targets Odin `dev-2026-12a`.^[Odin's Android support changed a lot around this release. Older guides that have you export `android_main`, or run `aapt` and `apksigner` by hand, describe the previous way of doing it.]

## How it works

Android starts apps from Java, but it ships a built-in activity called `NativeActivity` that loads a shared library and forwards events to it. Your Odin program is that library.

The `core:sys/android/native_app_glue` package connects the two. It runs your ordinary `main` on its own thread and turns the activity's callbacks into commands that you read in a loop.

## What to install

- **Odin**, `dev-2026-12a` or newer.
- **Android SDK**: `platform-tools` (for `adb`), `build-tools` and one platform.
- **Android NDK**: r28 or newer.^[Android 15 added devices with 16 KB memory pages. NDK r28 and newer align libraries for them by default.]
- **A JDK**, to sign the app.

With the SDK's `sdkmanager` command line tool:

```sh
sdkmanager "platform-tools" "build-tools;36.0.0" "platforms;android-36" "ndk;30.0.16248370"
```

Then tell Odin where things are:

```sh
export ODIN_ANDROID_SDK="$HOME/Android/Sdk"
export ODIN_ANDROID_NDK="$ODIN_ANDROID_SDK/ndk/30.0.16248370"
export JAVA_HOME="/path/to/jdk"   # not needed if java is on your PATH
```

Adjust the paths to your machine. The examples here use a Unix shell.

If you have never built an Android app on this computer, create the debug signing key once:

```sh
mkdir -p ~/.android
keytool -genkeypair -keystore ~/.android/debug.keystore -alias androiddebugkey \
    -storepass android -keypass android -keyalg RSA -validity 10000 \
    -dname "CN=Android Debug,O=Android,C=US"
```

The example below plays audio with `vendor:miniaudio`, whose C library you may have to build once:

```sh
sh "$(odin root)/vendor/miniaudio/src/build_miniaudio_android.sh"
```

## Project layout

```
minimal/
├── main.odin
└── apk/
    ├── AndroidManifest.xml
    ├── assets/             optional, your data files
    ├── res/                optional, icons and other Android resources
    └── lib/
        └── arm64-v8a/
            └── libmain.so  built by you
```

## The manifest

`apk/AndroidManifest.xml`:

```xml
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="com.example.minimal">

    <application
        android:label="Minimal"
        android:appCategory="game"
        android:debuggable="true">

        <activity
            android:name="android.app.NativeActivity"
            android:exported="true"
            android:screenOrientation="portrait"
            android:configChanges="orientation|screenSize|screenLayout|smallestScreenSize|keyboard|keyboardHidden|density|uiMode"
            android:enableOnBackInvokedCallback="false">

            <meta-data android:name="android.app.lib_name" android:value="main" />

            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
```

The lines that matter:

| Attribute | Why it is there |
|---|---|
| `package` | The app's unique ID. |
| `lib_name` | `main` means "load `libmain.so`". |
| `exported` | Lets the launcher start the activity. |
| `configChanges` | Stops Android from recreating the activity on rotation and similar changes. |
| `enableOnBackInvokedCallback` | `false` keeps the back button arriving as a key event.^[Apps targeting Android 16 stop receiving `KEYCODE_BACK` without this. Google calls the opt-out temporary, so expect to move to the newer back API eventually.] |
| `appCategory` | `game` keeps your orientation setting on large screens. Drop it, and `screenOrientation`, for a normal app. |
| `debuggable` | Lets you attach a debugger. Remove it for release. |

## The program

This is a complete `main.odin`. It draws a square where you touch, beeps on each tap, handles the back button and remembers the tap count.

```odin
package main

import "base:runtime"
import "core:log"
import "core:math"
import "core:os"
import "core:sync"
import "core:sys/android"
import glue "core:sys/android/native_app_glue"
import "vendor:egl"
import ma "vendor:miniaudio"
import gl "vendor:OpenGL"

SAMPLE_RATE :: 48000

display: egl.Display
surface: egl.Surface
ctx:     egl.Context
ready:   bool // there is a window to draw to
resumed: bool // the app is in the foreground

touch_x, touch_y: f32
touching: bool
taps: int

device: ma.device
audio_ok: bool
beep_frames: i32 // shared with the audio thread
phase: f32

// WINDOW ------------------------------

display_init :: proc(window: ^android.ANativeWindow) -> bool {
	display = egl.GetDisplay(egl.DEFAULT_DISPLAY)
	egl.Initialize(display, nil, nil) or_return

	attribs := [?]i32{
		egl.SURFACE_TYPE,    egl.WINDOW_BIT,
		egl.RENDERABLE_TYPE, egl.OPENGL_ES2_BIT,
		egl.RED_SIZE,   8,
		egl.GREEN_SIZE, 8,
		egl.BLUE_SIZE,  8,
		egl.NONE,
	}
	config: egl.Config
	count: i32
	egl.ChooseConfig(display, &attribs[0], &config, 1, &count) or_return
	if count == 0 do return false

	surface = egl.CreateWindowSurface(display, config, egl.NativeWindowType(window), nil)
	ctx_attribs := [?]i32{egl.CONTEXT_CLIENT_VERSION, 2, egl.NONE}
	ctx = egl.CreateContext(display, config, nil, &ctx_attribs[0])
	egl.MakeCurrent(display, surface, surface, ctx) or_return

	gl.load_gles_up_to(2, 0, egl.gl_set_proc_address)
	return true
}

display_term :: proc() {
	if display == nil do return
	egl.MakeCurrent(display, nil, nil, nil)
	if ctx != nil do egl.DestroyContext(display, ctx)
	if surface != nil do egl.DestroySurface(display, surface)
	egl.Terminate(display)
	display, surface, ctx = nil, nil, nil
}

// DRAWING -----------------------------

// x and y are in pixels from the top-left. OpenGL counts from the bottom-left.
fill_rect :: proc(x, y, w, h, screen_h: i32, r, g, b: f32) {
	gl.Scissor(x, screen_h - y - h, w, h)
	gl.ClearColor(r, g, b, 1)
	gl.Clear(gl.COLOR_BUFFER_BIT)
}

draw :: proc() {
	w, h: i32
	egl.QuerySurface(display, surface, egl.WIDTH, &w)
	egl.QuerySurface(display, surface, egl.HEIGHT, &h)

	gl.Viewport(0, 0, w, h)
	gl.Disable(gl.SCISSOR_TEST)
	gl.ClearColor(0.1, 0.1, 0.15, 1)
	gl.Clear(gl.COLOR_BUFFER_BIT)

	gl.Enable(gl.SCISSOR_TEST)
	size := w / 6
	fill_rect(i32(touch_x) - size/2, i32(touch_y) - size/2, size, size, h,
	          1, touching ? 0.4 : 0.9, 0.2)

	egl.SwapBuffers(display, surface) // waits for vsync
}

// AUDIO -------------------------------

audio_callback :: proc "c" (dev: ^ma.device, output, input: rawptr, frame_count: u32) {
	context = runtime.default_context()
	out := ([^]f32)(output)[:frame_count]
	for &s in out {
		s = 0
		if sync.atomic_load(&beep_frames) > 0 {
			sync.atomic_sub(&beep_frames, 1)
			s = math.sin(phase) * 0.2
			phase = math.mod(phase + math.TAU * 440 / SAMPLE_RATE, math.TAU)
		}
	}
}

audio_init :: proc() {
	config := ma.device_config_init(.playback)
	config.playback.format   = .f32
	config.playback.channels = 1
	config.sampleRate        = SAMPLE_RATE
	config.dataCallback      = audio_callback
	audio_ok = ma.device_init(nil, &config, &device) == .SUCCESS
	if !audio_ok do log.error("audio device init failed")
}

// LIFECYCLE ---------------------------

on_cmd :: proc(app: ^glue.android_app, cmd: i32) {
	switch cmd {
	case glue.APP_CMD_INIT_WINDOW:
		ready = display_init(app.window)
		if !ready do log.error("EGL init failed")
	case glue.APP_CMD_TERM_WINDOW:
		ready = false
		display_term()
	case glue.APP_CMD_RESUME:
		resumed = true
		if audio_ok do ma.device_start(&device)
	case glue.APP_CMD_PAUSE:
		resumed = false
		if audio_ok do ma.device_stop(&device)
		save()
	}
}

// INPUT -------------------------------

on_input :: proc(app: ^glue.android_app, event: ^android.AInputEvent) -> i32 {
	#partial switch android.AInputEvent_getType(event) {
	case .MOTION:
		#partial switch android.AMotionEvent_getAction(event).action {
		case .DOWN:
			touching = true
			taps += 1
			sync.atomic_store(&beep_frames, SAMPLE_RATE / 10)
		case .UP, .CANCEL:
			touching = false
		}
		touch_x = android.AMotionEvent_getX(event, 0)
		touch_y = android.AMotionEvent_getY(event, 0)
		return 1

	case .KEY:
		if android.AKeyEvent_getKeyCode(event) == .BACK {
			if android.AKeyEvent_getAction(event) == .UP {
				android.ANativeActivity_finish(app.activity)
			}
			return 1
		}
	}
	return 0 // let Android handle it (volume keys etc.)
}

// STORAGE -----------------------------

save :: proc() {
	n := i64(taps)
	// The working directory is the app's private storage.
	err := os.write_entire_file("taps.dat", (cast([^]byte)&n)[:size_of(n)])
	if err != nil do log.errorf("save failed: %v", err)
}

load :: proc() {
	data, err := os.read_entire_file("taps.dat", context.temp_allocator)
	if err == nil && len(data) == size_of(i64) {
		taps = int((cast(^i64)raw_data(data))^)
	}
}

// MAIN LOOP ---------------------------

main :: proc() {
	context.logger = log.create_console_logger() // goes to logcat

	app := glue.app()
	app.onAppCmd     = on_cmd
	app.onInputEvent = on_input

	load()
	log.infof("started, %d taps so far", taps)
	audio_init()
	defer if audio_ok do ma.device_uninit(&device)
	defer display_term()

	for app.destroyRequested == 0 {
		// Don't block while there is something to animate, sleep otherwise.
		timeout: i32 = ready && resumed ? 0 : -1
		for {
			source: ^glue.android_poll_source
			if android.ALooper_pollOnce(timeout, nil, nil, (^rawptr)(&source)) < 0 do break
			if source != nil do source.process(app, source)
			if app.destroyRequested != 0 do return
			timeout = 0
		}
		if ready && resumed do draw()
		free_all(context.temp_allocator)
	}
}
```

## Window and lifecycle

On Android your app does not own its window. The system hands you one and takes it back whenever it likes, for example when the user switches apps.

| Command | What to do |
|---|---|
| `APP_CMD_INIT_WINDOW` | Create the EGL surface and GPU resources. |
| `APP_CMD_TERM_WINDOW` | Destroy them. |
| `APP_CMD_RESUME` | Start audio and timers. |
| `APP_CMD_PAUSE` | Stop them and save. |
| `APP_CMD_LOST_FOCUS` | Pause your game. Something is covering it. |
| `APP_CMD_DESTROY` | Leave the loop and return from `main`. |

Three rules save a lot of trouble:

1. Never draw without a window.
2. Recreate every texture, shader and buffer after a new window, because the example destroys the whole context with the old one.
3. Save in `APP_CMD_PAUSE`. Android can kill a background app without telling you.

## The loop

`ALooper_pollOnce` delivers both lifecycle commands and input. Calling `source.process` runs your `on_cmd` or `on_input`.

The timeout is what keeps your app from draining the battery: `0` returns immediately so you can draw the next frame, `-1` sleeps until something happens. Drain all pending events before drawing.

For movement, measure the time between frames and scale by it, since screens run at 60, 90, 120 Hz or more:

```odin
// import "core:time"
last := time.tick_now() // before the loop; reset it on resume

// each frame
now := time.tick_now()
dt := f32(time.duration_seconds(time.tick_diff(last, now)))
last = now
dt = min(dt, 1.0/30.0) // avoid a huge jump after a stall
```

## Input

Touch arrives as motion events, in window pixels with the origin at the top-left. The example reads only the first finger.

For multitouch, also handle `.POINTER_DOWN` and `.POINTER_UP`. The action carries a `pointer_index` saying which finger changed. Track fingers by `AMotionEvent_getPointerId`, because indices shift when a finger lifts.

Return `1` for events you handled and `0` for the rest.

Android 15 and newer draw your window behind the status and navigation bars. Keep buttons inside `app.contentRect`, and check it on a real phone with a camera cutout.

## Drawing

The example uses the scissor test and `glClear` to fill rectangles. It needs no shaders and is enough to prove everything works.

For anything more you need a shader and a vertex buffer. Here is the smallest triangle. Put it in a second file, `triangle.odin`:

```odin
package main

import gl "vendor:OpenGL"

VERTEX :: `#version 100
attribute vec2 a_pos;
void main() { gl_Position = vec4(a_pos, 0.0, 1.0); }
`

FRAGMENT :: `#version 100
precision mediump float;
void main() { gl_FragColor = vec4(1.0, 0.6, 0.2, 1.0); }
`

program, vbo: u32

// Call after the EGL context exists.
triangle_init :: proc() -> bool {
	program = gl.load_shaders_source(VERTEX, FRAGMENT) or_return

	verts := [3][2]f32{{0, 0.5}, {-0.5, -0.5}, {0.5, -0.5}}
	gl.GenBuffers(1, &vbo)
	gl.BindBuffer(gl.ARRAY_BUFFER, vbo)
	gl.BufferData(gl.ARRAY_BUFFER, size_of(verts), &verts, gl.STATIC_DRAW)
	return true
}

// Call every frame, before SwapBuffers.
triangle_draw :: proc() {
	gl.UseProgram(program)
	gl.BindBuffer(gl.ARRAY_BUFFER, vbo)
	gl.EnableVertexAttribArray(0)
	gl.VertexAttribPointer(0, 2, gl.FLOAT, false, size_of([2]f32), 0)
	gl.DrawArrays(gl.TRIANGLES, 0, 3)
}
```

Call `triangle_init` at the end of `display_init`. Call `triangle_draw` in `draw`, just before `SwapBuffers`, after `gl.Disable(gl.SCISSOR_TEST)`.

Use `load_gles_up_to`, not the desktop `load_up_to`.

## Audio

miniaudio opens the device and calls you on a separate audio thread whenever it needs samples. Keep that callback short: no file access, no allocation, no long locks. Share data with it through atomics or a mutex held very briefly.

Stop the device on pause, or your app keeps making noise in the background.

To play sound files, miniaudio also has decoders and a higher level engine API.

## Assets and saving

Files in `apk/assets/` are packed into the APK. They are not normal files on disk, but `core:os` can read them under `/android_asset`:

```odin
data, err := os.read_entire_file("/android_asset/level1.txt", context.allocator)
```

`android.asset_read_entire_file("level1.txt")` does the same. For small assets that should live inside the library itself, `#load` works as usual.

Assets are read-only. Write saves to the working directory, which the glue sets to the app's private storage.

## Build and run

Connect a phone with USB debugging turned on, then:

```sh
mkdir -p apk/lib/arm64-v8a

# 1. compile to a shared library
odin build . -build-mode:shared -target:linux_arm64 -subtarget:android \
    -minimum-os-version:29 -debug -out:apk/lib/arm64-v8a/libmain.so

# 2. package and sign
odin bundle android apk -minimum-os-version:29 -out:minimal.apk

# 3. install and start
adb install -r minimal.apk
adb shell am start -n com.example.minimal/android.app.NativeActivity
```

- `-target` must come before `-subtarget`.
- `-minimum-os-version` is the oldest Android API level you support. The default is 34 (Android 14). The lowest allowed is 29 (Android 10).^[29 is the floor because Odin uses thread-local storage that Android only supports from that level.]
- The newest platform you have installed becomes the target SDK.

For an x86_64 emulator, use `-target:linux_amd64` and put the library in `apk/lib/x86_64/`. One APK can hold both.

## Debugging

### Logs

`log.*`, `fmt.println`, asserts and panics all end up in logcat:

```sh
adb logcat -c                                               # clear old logs
adb logcat --pid=$(adb shell pidof -s com.example.minimal)  # only your running app
```

If the app dies on startup there is no process ID to filter by, so run plain `adb logcat` and search for your package name.

### Crashes

Build with `-debug`, then let the NDK turn crash addresses into file names and line numbers:

```sh
adb logcat | "$ODIN_ANDROID_NDK/ndk-stack" -sym apk/lib/arm64-v8a
```

### Breakpoints

The easiest route is Android Studio: choose **Profile or Debug APK**, open your APK and attach to the running process. The NDK also includes LLDB if you prefer to set it up yourself.

### Looking at saved files

This works while the app is debuggable:

```sh
adb shell run-as com.example.minimal ls files
```

## Common problems

| Symptom | Likely cause |
|---|---|
| App closes at once | `lib_name` does not match the `.so` name, or the library is missing for the device's CPU. Check logcat. |
| Black screen | No `SwapBuffers`, drawing before `INIT_WINDOW`, or a shader that failed to compile. |
| Works once, black after switching apps | GPU resources were not recreated with the new window. |
| `Nothing calls 'main' on Android` | `native_app_glue` is not imported. |
| `Output directory ... does not exist` | Create `apk/lib/<abi>/` first. |
| Install fails with a signature mismatch | A copy signed with another key is installed. `adb uninstall com.example.minimal`. |

## Releasing

For a release build:

- Replace `-debug` with `-o:speed`.
- Remove `android:debuggable`.
- Add an icon in `res/`, and `android:versionCode` and `android:versionName` in the manifest.
- Sign with your own key using `-android-keystore` and `-android-keystore-alias`. Keep that key safe.
- For Google Play, build an app bundle with `-out:minimal.aab`. This needs `ODIN_ANDROID_BUNDLETOOL` set to the path of the bundletool `.jar`.

## Where to look next

The source is the best reference: `core/sys/android` for the NDK bindings, `vendor/android` for more Android APIs, including Java ones, and the comment at the top of `native_app_glue.odin`.
