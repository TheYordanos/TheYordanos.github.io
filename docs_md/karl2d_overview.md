---
title: Overview
description: Compact reference for Karl2D, a beginner friendly 2D game library for Odin (Windows, Linux, Mac, Web, Android).
project: Karl2D
order: 1
version: beta-2026-12
updated: 2026-12-28
source: https://github.com/karl-zylinski/karl2d
---

Library Author: [Karl Zylinski](https://zylinski.se/), Website: [karl2d.com](https://karl2d.com)

Karl2D makes 2D games in [Odin](https://odin-lang.org) with few dependencies and no emscripten for web builds. Everything is called as `k2.name`.^[`k2` is only the import alias used throughout this page, as in `import k2 "karl2d"`. It is not a built-in name.] This page follows the API overview file `karl2d.doc.odin`.

> **Status:** Karl2D is no longer developed or maintained. It is now public domain (Unlicense), so you can fork it or reuse parts of it without attribution.^[Unmaintained means you should not expect fixes, including for breakage caused by newer Odin releases. Keep a copy of the Karl2D code and note which Odin version your game builds with.] This page describes the code as of 2026-12-27.

## Getting started

Put the Karl2D repository in a `karl2d` subfolder of your game, then:

```odin
package hello_world

import k2 "karl2d"

main :: proc() {
	k2.init(1280, 720, "Greetings from Karl2D!")

	for k2.update() {
		k2.clear(k2.LIGHT_BLUE)
		k2.draw_text("Hellope!", {50, 50}, 100, k2.DARK_BLUE)
		k2.present()
	}

	k2.shutdown()
}
```

Run with `odin run .` from the game folder.^[Running from the game folder also matters for assets: relative file paths such as `"jump.wav"` are normally resolved from the working directory.]

## Conventions

- **Units:** pixels, radians, seconds. Origin is top-left, Y grows down^[To work in degrees, convert first, for example with `math.to_radians` from `core:math`. A camera with `flip_y` changes the origin and Y direction, see [Camera](#camera).]
- **Types:** `Vec2` is `[2]f32`, `Color` is `[4]u8`, `Rect` is `{x, y, w, h}` with `(x, y)` top-left
- **Loaders** return `(value, bool)`. Checking the `bool` is optional, failures are logged, and a failed value is safe to use but draws or plays nothing^[So both `tex := k2.load_texture_from_file("a.png")` and `tex, ok := ...` work. If something is invisible or silent, check the log for a failed load.]
- **Handles** (`Texture`, `Sound`, `Font`...) are cheap to copy. Procs that take a destroyed or finished handle are safe: they do nothing or return zero
- **Per-frame slices** from `get_events`, `get_typed_runes` and `get_touches` are only valid this frame. Clone with `slice.clone`^[`slice` is Odin's `core:slice` package. You own the clone, so delete it when you are done.]
- **`Maybe(...)` settings** (camera, shader, render texture, scissor): pass a value to enable, `nil` to reset

## Frame and window

| Procedure | Job |
|-----------|-----|
| `init(w, h, title, options, allocator)` | Open window, start renderer and audio. Call before almost everything (`get_monitors` is the exception).^[Image loading and editing also work before `init`, see [Images](#images).] Returns `^State` |
| `update()` | Read input, update frame time, run audio. Returns `false` when the player tries to close |
| `clear(color)` | Clear the screen (or the current render texture) |
| `present()` | Show the frame. Call it on web too. Also where the FPS limit sleeps |
| `shutdown()` | Close and clean up |
| `get_frame_time()` / `get_time()` | Seconds the last frame took (`f32`) / since start (`f64`) |

`update` is shorthand for `reset_frame_allocator`, `calculate_frame_time`, `update_audio` and `process_events`. Call them yourself for more control, and test `close_window_requested()`.

**`Init_Options`:** `window_mode` (`.Windowed`, `.Windowed_Resizable`, `.Borderless_Fullscreen`), `monitor`, `anti_alias`, `disable_auto_scale_hint`, `disable_vsync`, `fps_limit`, `depth_test`, `depth_range_min`/`depth_range_max`.

```odin
k2.init(1280, 720, "Game", options = { window_mode = .Windowed_Resizable, anti_alias = true })
```

| Window procedure | Job |
|------------------|-----|
| `get_screen_width/height/size`, `set_screen_size(w, h)` | Drawable area |
| `set_window_title`, `set_window_position`, `get_window_position` | Position does nothing on web. Get returns `{}` on web and Wayland |
| `set_window_mode`, `get_window_mode` | Switch modes |
| `set_vsync(bool)` | On by default. Can't be disabled on web |
| `set_fps_limit(fps)` | 0 means no limit (default). Sleeps in `present`. Not available on web |
| `get_window_scale()` | OS DPI scale (1.5 is 150%). **No automatic scaling:** multiply sizes yourself and use it as camera zoom^[At 150%, a 100 pixel wide button should cover 150 screen pixels. A camera with `zoom = k2.get_window_scale()` does that for everything drawn while it is set, including UI if you give UI its own camera. Listen for `Event_Window_Scale_Changed` if you cache sizes.] |
| `get_monitors()` | Callable before `init`. Slice and names are allocated: free them |
| `get_window_monitor`, `set_window_monitor(id)` | Which monitor |
| `set_window_icon(image)` | Image is copied. Returns `bool` |

## Input

Names end in `_went_down`, `_went_up` or `_is_held`. All are filled by `process_events`.^[`update` already calls `process_events`. `_went_down` and `_went_up` report a change during this frame, so use them for one-off actions. `_is_held` stays true for as long as the button is down.]

```odin
if k2.key_is_held(.Right) { player.x += 300 * k2.get_frame_time() }
if k2.key_went_down(.Space) { jump() }
```

^[In the snippet above, multiplying by the frame time makes `300` mean 300 pixels per second at any frame rate. `player` and `jump` stand for your own code.]

| Device | Procedures |
|--------|------------|
| Keyboard | `key_went_down(key, allow_repeat := false)`, `key_went_up`, `key_is_held`, `get_typed_runes` (for text fields), `get_held_modifiers` |
| Mouse | `mouse_button_went_down/up/is_held(.Left/.Right/.Middle)`, `get_mouse_position`, `get_mouse_delta`, `get_mouse_wheel_delta`, `get_mouse_wheel_delta_horizontal`, `set_mouse_locked`, `is_mouse_locked` |
| Touch | `get_touches` returns `Touch{id, position, delta, went_down, went_up, cancelled}`. Identify fingers by `id`.^[Don't rely on a finger's index in the slice to identify it between frames.] Max 11 |
| Gamepad | `is_gamepad_active(i)`, `gamepad_button_went_down/up/is_held(i, button)`, `get_gamepad_axis(i, axis)`, `set_gamepad_vibration(i, left, right)`. 4 pads (`MAX_GAMEPADS`) |

- **Modifiers:** `get_held_modifiers() == { .Control, .Shift }` is true only for exactly those (left or right)^[To ask only whether Control is held, regardless of other modifiers, use `.Control in k2.get_held_modifiers()`.]
- **Mouse lock** can be undone by the OS, so check `is_mouse_locked()`. Use `get_mouse_delta` while locked. It does not hide the cursor^[For mouse-look style controls, also call `set_cursor_hidden(true)`.]
- **Touch emulation:** `set_mouse_touch_emulation(.Touch_To_Mouse)` is the default. Use `.None` if you handle both yourself, or `.Mouse_To_Touch` to test touch on desktop^[With the default, handling both touch and mouse input can make one tap trigger your action twice.]
- **Gamepad:** sticks are -1 to 1, triggers 0 to 1.^[Physical sticks often don't rest at exactly zero. Ignore small values (a dead zone) to avoid drift.] Face buttons are positional: `.Right_Face_Down` is A on Xbox and X on PlayStation. Others: `.Left_Face_*` (d-pad), `.Left/Right_Shoulder`, `.Left/Right_Trigger`, `.Left/Right_Stick_Press`, `.Middle_Face_Left/Middle/Right`. Axes: `.Left_Stick_X/Y`, `.Right_Stick_X/Y`, `.Left_Trigger`, `.Right_Trigger`
- **Keys:** `Keyboard_Key` has `.A`-`.Z`, `.N0`-`.N9`, arrows, `.Space`, `.Enter`, `.Escape`, `.Tab`, `.F1`-`.F12`, `.Left_Shift` and the other modifiers, numpad `.NP_*`, punctuation

**Events:** `get_events()` lists everything that happened, including things polling can't see:

```odin
for event in k2.get_events() {
	#partial switch e in event {
	case k2.Event_Screen_Resize: relayout(e.width, e.height)
	case k2.Event_Window_Unfocused: pause_game()
	}
}
```

Types: `Event_Key_Went_Down/Up/Repeat`, `Event_Typed_Rune`, `Event_Mouse_Move/Wheel/Wheel_Horizontal/Teleported`, `Event_Mouse_Button_Went_Down/Up`, `Event_Gamepad_Button_Went_Down/Up`, `Event_Touch_Went_Down/Moved/Went_Up/Cancelled`, `Event_Screen_Resize`, `Event_Window_Focused/Unfocused/Scale_Changed`, `Event_Close_Window_Requested`. Stick and trigger movement is not an event.^[Read sticks and triggers every frame with `get_gamepad_axis`.]

## Drawing

| Procedure | Notes |
|-----------|-------|
| `draw_rect(rect, color, origin, rotation)` | `origin` is the rotation pivot and shifts the rect. `{w/2, h/2}` rotates around the center^[The `origin` point of the rect is placed at `(x, y)`. With `{w/2, h/2}`, `(x, y)` becomes the center, so add the same offset to the position if the rect should stay where it was.] |
| `draw_rect_vec(pos, size, color, ...)` | Same, from position and size |
| `draw_rect_outline(rect, thickness, color, placement, origin, rotation)` | `placement` is `.Inside` (default), `.Center` or `.Outside` |
| `draw_rect_outline_vec(pos, size, thickness, color, ...)` | Same, from position and size |
| `draw_circle(center, radius, color, segments := 16)` | Made of slices, raise `segments` for big circles |
| `draw_circle_outline(center, radius, thickness, color, placement, segments)` | A ring. `placement` as above, default `.Inside` (older versions centered it on the edge). Name `segments` when passing it^[That is, write `segments = 48`. Passed by position, a number would land in the `placement` slot.] |
| `draw_line(start, end, thickness, color)` | |
| `draw_line_strip(points, thickness, color, closed := false)` | Connected lines. `closed` joins the last point to the first |
| `draw_triangle([3]Vec2, color)` | Winding does not matter |
| `draw_texture(tex, pos, origin, rotation, tint := WHITE)` | `tint` multiplies colors^[`WHITE` leaves the texture unchanged. A tint can darken or recolor, but it cannot make pixels brighter.] |
| `draw_texture_rect(tex, source, pos, ...)` | Draw the `source` region (texture pixels). Negative `w`/`h` flips |
| `draw_texture_fit(tex, source, dest, ...)` | Stretch `source` into `dest` |
| `draw_text(text, pos, size, color, font, origin, rotation)` | `pos` is top-left. Stays sharp with a camera |
| `measure_text(text, size, font)` | Returns `Vec2`^[Pass the same `size` and `font` that you draw with, or the result won't match.] |

```odin
middle := k2.rect_middle(k2.get_texture_rect(tex))
k2.draw_texture(tex, pos + middle, middle, rot)        // rotate around the center

size := k2.measure_text("Game Over", 64)
k2.draw_text("Game Over", (k2.get_screen_size() - size) / 2, 64, k2.WHITE)
```

**Colors:** `WHITE BLACK BLANK RED GREEN BLUE ORANGE PURPLE MAGENTA YELLOW BROWN` with `LIGHT_`/`DARK_` variants, `LIGHT_GRAY GRAY DARK_GRAY`, and Raylib-style `RL_*`. `color_alpha(c, a)` replaces alpha.^[`a` is a `u8` like the other channels, so half transparent is about 128, not 0.5.]

**Batching:** draws are collected and sent on `present`, `clear`, a full vertex buffer, or when you destroy a resource in use (or call `draw_current_batch`). These start a **new draw call**: a different texture, `set_shader`, `set_blend_mode`, `set_scissor_rect`, `set_camera`, `set_render_texture`. `set_z` does not. Use an atlas and group draws by texture.^[An atlas is one large texture holding many sprites, each drawn with `draw_texture_rect`. Don't worry about batching until draw performance is actually a problem.]

## Textures and images

A `Texture` is a handle to a GPU texture, so query its size with `get_texture_width/height/size` (there are no `width`/`height` fields). An `Image` is the CPU-side counterpart, see [Images](#images).

| Procedure | Job |
|-----------|-----|
| `load_texture_from_file(name, options)` | PNG, JPEG, BMP, TGA, QOI. Decoded by Odin's `core:image`, so format support follows your compiler version |
| `load_texture_from_bytes(bytes, options)` | Encoded file in memory, e.g. `#load("a.png")`. Use on web |
| `load_texture_from_bytes_raw(bytes, w, h, format, options)` | Headerless pixels |
| `load_texture_from_image(image, options)` | From an `Image` |
| `load_texture_from_mipmap_images(images)` | Mipmap from images. The first is full size, each next is the size from `get_mip_level_width/height` |
| `create_texture(w, h, format, mip_levels := 1)` | Empty texture |
| `update_texture(tex, bytes, rect, pitch := 0, mip_level := 0)` | Overwrite a region. `rect` must fit the chosen mip level |
| `is_texture_valid(tex)` | `false` for `TEXTURE_NONE` or a destroyed texture |
| `get_texture_rect(tex)` | `{0, 0, w, h}` |
| `get_texture_width/height(tex)`, `get_texture_size(tex)` | `int`, `int`, `Vec2`. Zero for invalid textures |
| `destroy_texture(tex)` | |

**Load options** is a struct: `{ premultiply_alpha = true }` for use with `set_blend_mode(.Premultiplied_Alpha)`,^[Use the two together. Mixing premultiplied pixels with the `.Alpha` blend mode, or the reverse, gives wrong-looking transparent edges.] and `generate_mipmap`/`mip_levels` for mipmaps (`mip_levels` of 0 gives a full chain). `Pixel_Format`: `RGBA_8_Norm`, `RG_8_Norm`, `R_8_Norm`, `R_8_UInt`, `RGBA_32_Float`, `RGB_32_Float`, `RG_32_Float`, `R_32_Float`. `pixel_format_size(f)` gives bytes per pixel.

**Mipmaps** are smaller copies of a texture that avoid artifacts when it is drawn scaled down. `generate_mipmap(tex)` needs a texture made with 2 or more levels. Helpers: `get_max_mip_levels(w, h)`, `get_mip_level_width/height(level_0_size, level)`, `get_texture_mip_levels(tex)`.

**Filtering and wrapping:**

- `set_texture_filter(tex, .Point/.Linear)` is pixelated or smooth, for scaling up, down and mips^[For pixel art you usually want `.Point`.]
- `set_texture_wrap(tex, wrap)` decides what happens when a `source` rect reaches outside the texture: `.Clamp`, `.Repeat`, `.Mirrored_Repeat` or `.Border` (web falls back to `.Clamp`)^[Only `.Border` falls back on web. The other wrap modes work there.]
- `set_texture_sampler(tex, sampler)` controls everything per texture. A `Texture_Sampler` has `scale_down_filter`, `scale_up_filter`, `mip_filter`, `wrap_x`, `wrap_y` and `wrap_border_color` (`.Transparent_Black`, `.Black` or `.White`). Pass `nil` to use the default sampler. `get_texture_sampler(tex)` reads it
- `set_default_texture_sampler(s)` and `get_default_texture_sampler()` change what textures without their own settings use

The sampler is copied into the queued draw call, so changing it after a draw does not affect that draw.

**Render textures** let you draw into a texture. `create_render_texture(w, h, mip_levels := 1)` (call `generate_mipmap` to fill extra levels), `set_render_texture(rt)` (`nil` returns to the screen), `destroy_render_texture(rt)`. Use `rt.texture` like any texture. `clear` clears the current target.

```odin
k2.set_render_texture(minimap)
k2.clear(k2.DARK_GREEN)
draw_world_small()
k2.set_render_texture(nil)
```

^[Create `minimap` once, not every frame. The snippet only fills it: draw `minimap.texture` afterwards to see it on screen.]

## Images

An `Image` (`pixels []Color`, `width`, `height`) is in RAM, always RGBA8 with straight alpha. Loading, creating and editing images works before `init`. Reading the screen or a render texture needs the renderer.

| Procedure | Job |
|-----------|-----|
| `create_image(w, h, allocator)` | New blank image |
| `load_image_from_file/bytes(data, allocator, temp_allocator)` | From a file or an encoded file in memory |
| `load_image_from_screen(allocator)` | Screenshot. Draws the current batch first, may be slow |
| `load_image_from_render_texture(rt, allocator, mip_level := 0)` | Read back a render texture, may be expensive |
| `destroy_image(img, allocator)` | Pass the allocator you created it with |
| `image_get_pixel(img, x, y)`, `image_set_pixel(img, x, y, color)` | One pixel |
| `image_fill(img, color)`, `image_fill_rect(img, rect, color)` | Fill |
| `image_blit(dst, pos, src)` | Copy `src` into `dst` |
| `image_blit_rect(dst, pos, src, src_rect)` | Copy part of `src` |
| `image_blit_fit(dst, dst_rect, src, src_rect)` | Copy and rescale (point filtering) |
| `get_image_rect(img)` | `{0, 0, w, h}` |
| `save_image_to_file(img, name, format)` | `.PNG`, `.QOI`, `.TGA`, `.BMP`, `.JPEG`. The file extension is ignored^[`format` alone decides what is written. A file named `shot.png` saved with `.BMP` contains BMP data.] |
| `save_image_to_bytes(img, format)` | A complete encoded file in memory |

## Fonts

`FONT_DEFAULT` is built-in Roboto. Pass a `Font` as the `font` argument to `draw_text`/`measure_text`.

| | Static | Dynamic |
|--|--------|---------|
| Load | `load_static_font_from_file/bytes(data, font_size, codepoints)` | `load_dynamic_font_from_file/bytes(data)` |
| How | Baked once at one size. ASCII unless you pass `codepoints`^[Letters such as `é`, `ö` or `ł` are not ASCII, so include them in `codepoints` or use a dynamic font.] | Shared atlas grows as you draw. Any size |

The shared atlas maxes at 4096×4096. When full, the least recently used 50% of glyphs are dropped. `Font_Options`: `premultiply_alpha`, `filter`, `font_index` (for `.ttc`). A failed load draws with the default font. `destroy_font(font)`.

## Audio

Mixer runs at 44100 Hz. `update` runs `update_audio`, which must run once per frame.

| Type | Meaning |
|------|---------|
| `Audio_Clip` | Fully loaded audio (WAV, OGG). For effects |
| `Sound` | A persistent, controllable way to play a clip. Remembers its settings, can loop |
| `Audio_Stream` | OGG decoded bit by bit. For music. Controlled directly, no `Sound` needed |

```odin
// fire and forget
sfx := k2.load_audio_clip_from_file("jump.wav")
k2.play_audio_clip(sfx, volume = 0.8, pitch = 1.2)

// controllable and loopable
engine := k2.create_sound(engine_clip, loop = true)
k2.play_sound(engine)
k2.set_sound_pitch(engine, 1.0 + speed * 0.5)

// music
music := k2.load_audio_stream_from_file("music.ogg")
k2.set_audio_stream_loop(music, true)
k2.play_audio_stream(music)
// every frame:
k2.update_audio_stream(music)
```

^[Load clips, sounds and streams once at startup, not inside the frame loop. Forgetting `update_audio_stream` is a likely cause of music not playing properly, since `update` does not list it among the calls it makes.]

- **Clips:** `load_audio_clip_from_file/bytes` (bytes must be the **whole file**), `load_audio_clip_from_bytes_raw(bytes, format, sample_rate, channels)`, `destroy_audio_clip` (also stops its instances and destroys its `Sound`s), `get_audio_clip_duration`, `count_audio_clip_instances` (includes paused), `count_sounds_from_clip`
- **`play_audio_clip(clip, volume, pan, pitch, bus)`:** fire and forget, returns nothing and **cannot loop**. Volume is 0 to 1, pan -1 to 1, pitch 0.01 and up^[Pan -1 is left, 0 is center and 1 is right. Pitch 1 is unchanged.]
- **Sounds:** `create_sound(clip, volume, pan, pitch, loop, bus)`, `play_sound` (restarts if playing), `pause_sound` (`play_sound` resumes), `stop_sound`, `destroy_sound`, `sound_is_playing`, `sound_is_paused`. Settings: `set_sound_volume/pan/pitch/loop/time/bus`. Read: `get_sound_time`, `get_sound_duration`. Settings stay for the next play. `set_sound_time` on a stopped or paused sound is where it starts
- **Streams:** `load_audio_stream_from_file/bytes` (bytes are **not copied**, keep them alive),^[Data embedded with `#load` lasts for the whole program. A buffer you read or allocate yourself must not be freed before `destroy_audio_stream`.] `update_audio_stream` every frame (safe on one thread per stream), `destroy_audio_stream`. A stream can only play once at a time
- **Stream control:** `play_audio_stream` (restarts if playing, resumes if paused), `pause_audio_stream`, `stop_audio_stream` (rewinds), `audio_stream_is_playing`, `audio_stream_is_paused`, `set_audio_stream_volume/pan/pitch/loop/bus/time`, `get_audio_stream_time`, `get_audio_stream_duration`
- **Buses** group sounds: `create_audio_bus`, `destroy_audio_bus`, `set_audio_bus_volume/pan`, `set_audio_bus_effect(bus, proc, user_data)`. `AUDIO_BUS_MASTER` is the default, so `set_audio_bus_volume(k2.AUDIO_BUS_MASTER, v)` sets master volume. Streams use `set_audio_stream_bus`
- **Effects:** `proc(samples: [][2]Audio_Sample, user_data: rawptr)` edits the bus mix in place. State must live in `user_data`

## Camera

```odin
Camera :: struct { target, offset: Vec2, rotation, zoom: f32, flip_y: bool }
```

`set_camera(cam)` applies to all later draws. `set_camera(nil)` returns to none.

- `target` is the world point at the top-left of the screen. Set `offset` to half the screen size to center it^[More generally, `target` is the world point that appears at the screen position `offset`. It is at the top-left only while `offset` is zero.]
- `zoom` bigger is closer. 0 counts as 1. For a fixed visible height use `f32(k2.get_screen_height()) / wanted_height`
- `flip_y` makes the origin bottom-left, Y up and rotation reversed. `Rect`s, textures and text then anchor at the bottom-left. This suits Box2D. The `rect_top_*`, `rect_bottom_*` and `rect_cut_*` helpers still assume top-left, so use `flip_y` only for the world camera and draw UI without it

```odin
camera.target = player.pos
camera.offset = k2.get_screen_size() / 2
k2.set_camera(camera); draw_world(); k2.set_camera(nil); draw_ui()

world_mouse := k2.screen_to_camera(k2.get_mouse_position(), camera)
```

`screen_to_camera` and `camera_to_screen` convert points.^[`get_mouse_position` gives screen coordinates. Convert before comparing it with anything in the world, such as when clicking on an enemy.] `camera_view_matrix` and `camera_inverse_view_matrix` return the `Mat4`s behind them.

## Shaders

Shaders are written once in GLSL (close to version 330, with some features removed). Karl2D's own compiler turns them into what each backend needs. See `default_shaders` for the format.^[Start by copying a default shader and changing it. This page does not list which GLSL features are removed.] Loading is two steps: compile, then load.

```odin
compiled, errors, compiled_ok := k2.compile_shader_from_files("", "wave.glsl")
if !compiled_ok { panic(k2.format_shader_compile_errors(errors, "Shader failed")) }

shader, load_error, loaded := k2.load_shader(compiled)
if !loaded { panic(load_error) }
```

| Procedure | Job |
|-----------|-----|
| `compile_shader_from_files(vert, frag, allocator, debug_info)` | `""` means the default shader for that stage. `#include` is resolved for you |
| `compile_shader_from_bytes(vert, frag, ...)` | From memory. Use `DEFAULT_VERTEX_SHADER`/`DEFAULT_FRAGMENT_SHADER` for defaults. Pass `load_include` if you use `#include` |
| `format_shader_compile_errors(errors, heading)` | One readable string |
| `load_shader(compiled, input_formats)` | Returns `(Shader, Load_Shader_Error, bool)` |
| `set_shader(shader)` / `set_shader(nil)` | Use / back to default. `get_default_shader()` |
| `set_shader_constant(shader, loc, val)` | `loc := shader.constant_lookup["name"]`^[A constant is what GLSL calls a uniform. Check the spelling of `"name"` against your shader if a value seems to have no effect.] |
| `set_shader_texture(shader, bindpoint, tex)` | Extra textures. `shader.texture_lookup["name"]` |
| `override_shader_input(shader, index, val)` | Per-object vertex input data |
| `destroy_shader` | |

- Compile errors and load errors are only valid during the current frame
- A shader that failed to load is safe to pass to `set_shader`, which then does nothing
- Default inputs are position, texcoord and color. `input_formats` (`{name, format}`) can usually stay default
- To compile ahead of time: `odin run karl2d/shader_compiler -- vertex.glsl fragment.glsl -out:my_shader.k2shader`, then cast the file's bytes to `k2.Compiled_Shader`
- **Upgrading:** `load_shader_from_file/bytes` were removed, `layout_formats` is now `input_formats`, and HLSL or WebGL-specific sources must be rewritten as GLSL

## Math helpers

| Group | Procedures |
|-------|-----------|
| Overlap | `rect_overlapping(a, b)`, `rect_overlap(a, b) -> (Rect, bool)`, `point_in_rect(p, r)` |
| Points | `rect_middle` (also `rect_center`/`rect_centre`), `rect_top_left/middle/right`, `rect_bottom_left/middle/right`, `rect_left_middle`, `rect_right_middle`, `rect_from_pos_size` |
| Size | `rect_shrink(r, x, y)`, `rect_expand(r, x, y)`: each edge moves, so width changes by `2x` |
| Cut | `rect_cut_top/bottom/left/right(&r, size, margin)` returns the strip and shrinks `r` by `size + margin` |
| Split | `rect_split_left/right/top/bottom(r, size, margin)` returns two new rects without modifying `r` |
| Other | `rotate(v, radians)` around `(0, 0)`,^[To rotate around another point, use `k2.rotate(v - pivot, angle) + pivot`.] `color_alpha(c, a)` |

```odin
screen := k2.Rect { 0, 0, 800, 600 }
header  := k2.rect_cut_top(&screen, 60, 8)   // {0, 0, 800, 60}, screen is now {0, 68, 800, 532}
sidebar := k2.rect_cut_left(&screen, 200, 8)
```

^[After the last line, `sidebar` is `{0, 68, 200, 532}` and `screen` is `{208, 68, 592, 532}`.]

## Misc

- **Blend:** `set_blend_mode(.Alpha | .Premultiplied_Alpha | .Additive)`. Default `.Alpha`^[Here `|` means "one of these". Pass a single mode.]
- **Scissor:** `set_scissor_rect(rect)` clips to a screen rect, `nil` turns it off
- **Depth:** set `depth_test` in `Init_Options`, then `set_z(z)` (higher is in front, `get_z()` reads it). Default range -1 to 1. Without `depth_test` it has no effect^[Karl2D's default shader does not discard transparent pixels, so partly transparent sprites can hide things drawn behind them later. If edges look wrong, draw transparent things from back to front.]
- **Cursors:** `set_cursor(.Hand)` with `Default Text Hand Crosshair Wait Progress Resize_EW Resize_NS Resize_NESW Resize_NWSE Move Not_Allowed` (missing ones fall back, e.g. macOS lacks `Wait` and diagonal resize). `create_custom_cursor(image, hotspot)`, `destroy_custom_cursor`. `set_cursor_hidden(bool)` and `is_cursor_hidden()`. The OS can unhide it, so check
- **URLs:** `open_url(url)` needs `https://`, `http://` or `file:///` and no spaces.^[Encode spaces as `%20`.] Returns `.None`, `.Invalid_URL` or `.Failed_To_Open`
- **Icon and logo:** `make_karl2d_icon(size)` (multiple of 16), `make_karl2d_logo(width)` (multiple of 30). Both take an optional `allocator`. Free with `destroy_image`
- **Hot reload:** keep the pointer from `init` and call `set_internal_state(ptr)` after reloading the library^["The library" means your reloaded game library. Without this call, the freshly loaded code does not know about the existing window and renderer.]
- **Experimental UI:** `ui_button(rect, text) -> bool`, `ui_button_width(text, height)`. Copy it into your code rather than depend on it

## Web builds

The browser calls your code once per redraw, so split `main` into `init` and `step`:

```odin
main :: proc() { init(); for step() {}; shutdown() }

init :: proc() { k2.init(1280, 720, "Game") }

step :: proc() -> bool {
	if !k2.update() { return false }
	k2.clear(k2.LIGHT_BLUE)
	k2.present()
	return true
}

shutdown :: proc() { k2.shutdown() }
```

^[Add the `package` and `import` lines from [Getting started](#getting-started). The web build calls `init`, `step` and `shutdown` by name and does not run `main`, so put all setup in `init`. State that must survive between frames has to live outside `step`, for example in global variables.]

Build with `odin run karl2d/build_web -- .` (add `-debug` after `--` for symbols, `-o:speed` or `-o:size` to optimize). Output goes to `bin/web`. If the page is blank, serve it with `python -m http.server` from that folder.^[Then open the address it prints, normally port 8000, instead of opening the HTML file directly.] On Linux and Mac you may need an `lld` package for `wasm-ld`.

There is no file system on web, so use `_from_bytes` with `#load`:

```odin
k2.load_texture_from_bytes(#load("image.png"))
```

^[`#load` embeds the file at compile time, with the path relative to the source file that contains it. This differs from runtime loading paths.]

To share code, define `load_texture :: proc($name: string)` twice: once in a file starting `#+build !js` (calls `load_texture_from_file(name)`), once in a file starting `#+build js` (calls `load_texture_from_bytes(#load(name))`). The `$` makes `name` a compile-time constant, which `#load` needs.^[Each version also needs to declare a return type and return the loaded texture.]

## Android builds

```
odin run karl2d/build_android -- . -run
```

- `-run` installs and starts the app on a phone connected with USB or wireless debugging. Without it you get an `.apk`
- No Android SDK or Java? `odin run karl2d/build_android/setup` downloads a portable copy
- Bundle assets with `-assets:sprites/*.png` (file, folder or pattern, repeatable).^[Some shells expand `*` themselves. Quote the argument, as in `"-assets:sprites/*.png"`, if the pattern does not arrive as written.] Karl2D's loaders find them. Your own file code needs the `/android_asset/` prefix
- Builds `arm64-v8a` with minimum OS version 29 by default.^[29 is the Android API level, which corresponds to Android 10.] Change CPU types with `-abis:`

## Platform notes

Platforms: Windows, Linux, Mac, Web and Android. Backends: D3D11, OpenGL (including GL ES) and WebGL. On Windows pick with `-define:KARL2D_RENDER_BACKEND=gl` or `d3d11`. On Linux Karl2D tries Wayland, then X11 at runtime. Override with `KARL2D_LINUX_WINDOWING=x11` or `wayland`.^[This is an environment variable set when launching the game, unlike the `-define:` compiler flag above.]
