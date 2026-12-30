---
title: Examples
description: Small, complete Karl2D programs for movement, drawing, cameras, images, audio and shaders in Odin.
project: Karl2D
order: 2
version: beta-2026-12
updated: 2026-12-28
source: https://github.com/karl-zylinski/karl2d/tree/master/examples
---

Each example is a complete program that needs no asset files. Put Karl2D in a `karl2d` subfolder, save one example as `game.odin` and run `odin run .`.^[Keep one example in the folder at a time, since each has its own `package` name and `main`.] The procedures used here are described in the Overview.^[Most examples use fixed pixel positions. On a display with OS scaling the window can be larger than requested, so the drawing may fill only part of it.] Karl2D is no longer maintained, and these were written against its code from 2026-12-27.

The official [examples folder](https://github.com/karl-zylinski/karl2d/tree/master/examples) has larger programs.

## Move and collide

Arrow keys or WASD move the player. Touching the coin moves it.^[The coin can reappear under the player, which scores another point straight away.]

```odin
package move_and_collide

import k2 "karl2d"
import "core:fmt"
import "core:math/linalg"
import "core:math/rand"

main :: proc() {
	k2.init(800, 600, "Move and collide")

	player := k2.Rect {100, 100, 40, 40}
	coin := k2.Rect {500, 300, 20, 20}
	score := 0

	for k2.update() {
		move: k2.Vec2
		if k2.key_is_held(.Left) || k2.key_is_held(.A) { move.x -= 1 }
		if k2.key_is_held(.Right) || k2.key_is_held(.D) { move.x += 1 }
		if k2.key_is_held(.Up) || k2.key_is_held(.W) { move.y -= 1 }
		if k2.key_is_held(.Down) || k2.key_is_held(.S) { move.y += 1 }

		// normalize0 stops diagonal movement from being faster
		step := linalg.normalize0(move) * 300 * k2.get_frame_time()
		screen := k2.get_screen_size()
		player.x = clamp(player.x + step.x, 0, screen.x - player.w)
		player.y = clamp(player.y + step.y, 0, screen.y - player.h)

		if k2.rect_overlapping(player, coin) {
			score += 1
			coin.x = rand.float32_range(0, screen.x - coin.w)
			coin.y = rand.float32_range(0, screen.y - coin.h)
		}

		k2.clear(k2.DARK_GRAY)
		k2.draw_rect(player, k2.LIGHT_BLUE)
		k2.draw_rect(coin, k2.YELLOW)
		k2.draw_text(fmt.tprintf("Score: %v", score), {20, 20}, 40, k2.WHITE)
		k2.present()

		free_all(context.temp_allocator)
	}

	k2.shutdown()
}
```

^[`fmt.tprintf` allocates from the temporary allocator, so `free_all(context.temp_allocator)` releases that memory once per frame. `k2.update` does not do this for you.]

## Shapes and outlines

Outlines are drawn inside the shape unless you pass another `Outline_Placement`.^[The choices are `.Inside`, `.Center` and `.Outside`.]

```odin
package shapes

import k2 "karl2d"

main :: proc() {
	k2.init(800, 400, "Shapes")

	zigzag := []k2.Vec2 { {60, 320}, {160, 260}, {260, 320}, {360, 260}, {460, 320} }

	for k2.update() {
		k2.clear(k2.WHITE)

		box := k2.Rect {60, 60, 120, 120}
		k2.draw_rect(box, k2.LIGHT_GRAY)
		k2.draw_rect_outline(box, 8, k2.DARK_BLUE)

		k2.draw_circle({320, 120}, 60, k2.LIGHT_GRAY, segments = 48)
		k2.draw_circle_outline({320, 120}, 60, 8, k2.RED, placement = .Outside, segments = 48)

		k2.draw_triangle({{460, 180}, {520, 60}, {580, 180}}, k2.ORANGE)

		spin := f32(k2.get_time())
		k2.draw_rect({700, 120, 90, 90}, k2.PURPLE, origin = {45, 45}, rotation = spin)

		k2.draw_line_strip(zigzag, 6, k2.DARK_GREEN)

		k2.present()
	}

	k2.shutdown()
}
```

^[The rotating square uses `origin = {45, 45}`, half its size, so `{700, 120}` is its center and not its top-left corner.]

## Sprite animation from an image

Builds a two frame sprite sheet in memory, uploads it and plays it. Space flips the sprite.^[A negative `source.w` mirrors the same frame. `source.x` does not need to change.]

```odin
package sprite_animation

import k2 "karl2d"

main :: proc() {
	k2.init(640, 360, "Sprite animation")

	sheet := k2.create_image(32, 16)
	k2.image_fill_rect(sheet, {4, 4, 8, 8}, k2.YELLOW)
	k2.image_fill_rect(sheet, {18, 6, 12, 6}, k2.YELLOW)

	tex := k2.load_texture_from_image(sheet)
	k2.destroy_image(sheet)
	k2.set_texture_filter(tex, .Point)

	flipped := false

	for k2.update() {
		if k2.key_went_down(.Space) { flipped = !flipped }

		frame := int(k2.get_time() * 4) % 2
		source := k2.Rect {f32(frame * 16), 0, 16, 16}
		if flipped { source.w = -source.w }

		k2.clear(k2.DARK_BLUE)
		k2.draw_texture_fit(tex, source, {240, 100, 160, 160})
		k2.present()
	}

	k2.destroy_texture(tex)
	k2.shutdown()
}
```

^[`load_texture_from_image` copies the pixels to the GPU, so the image can be destroyed right away. `.Point` keeps the pixels sharp when the 16×16 frame is drawn at 160×160.]

## Follow camera with a fixed view height

The world is always 360 units high, whatever the window size. The text is drawn without the camera.^[Only the height is fixed. A wider window shows more of the world to the sides.]

```odin
package follow_camera

import k2 "karl2d"

main :: proc() {
	k2.init(1280, 720, "Camera", options = {window_mode = .Windowed_Resizable})

	player: k2.Vec2

	for k2.update() {
		dt := k2.get_frame_time()
		if k2.key_is_held(.Left) { player.x -= 200 * dt }
		if k2.key_is_held(.Right) { player.x += 200 * dt }
		if k2.key_is_held(.Up) { player.y -= 200 * dt }
		if k2.key_is_held(.Down) { player.y += 200 * dt }

		camera := k2.Camera {
			target = player,
			offset = k2.get_screen_size() / 2,
			zoom = f32(k2.get_screen_height()) / 360,
		}
		mouse := k2.screen_to_camera(k2.get_mouse_position(), camera)

		k2.clear(k2.DARK_GREEN)
		k2.set_camera(camera)

		for x in -10..=10 {
			for y in -10..=10 {
				k2.draw_circle({f32(x) * 80, f32(y) * 80}, 4, k2.GREEN)
			}
		}

		k2.draw_circle(player, 16, k2.WHITE)
		k2.draw_circle_outline(mouse, 10, 2, k2.YELLOW)

		k2.set_camera(nil)
		k2.draw_text("Arrows move", {20, 20}, 32, k2.WHITE)
		k2.present()
	}

	k2.shutdown()
}
```

^[The mouse position is converted with the same camera that is used for drawing, so the yellow ring stays under the cursor at any zoom.]

## Buttons and layout

Splits the screen with the `rect_cut_*` helpers. `ui_button` is experimental.^[It both draws the button and returns `true` when it is clicked or tapped.]

```odin
package buttons

import k2 "karl2d"
import "core:fmt"

main :: proc() {
	k2.init(800, 600, "Buttons", options = {window_mode = .Windowed_Resizable})

	count := 0

	for k2.update() {
		k2.clear(k2.LIGHT_GRAY)

		screen := k2.rect_from_pos_size({}, k2.get_screen_size())
		header := k2.rect_cut_top(&screen, 60, 0)
		footer := k2.rect_cut_bottom(&screen, 60, 0)

		k2.draw_rect(header, k2.DARK_GRAY)
		k2.draw_text("Counter", k2.rect_top_left(k2.rect_shrink(header, 12, 12)), 36, k2.WHITE)

		buttons := k2.rect_shrink(footer, 10, 10)
		if k2.ui_button(k2.rect_cut_left(&buttons, 120, 10), "Add") { count += 1 }
		if k2.ui_button(k2.rect_cut_left(&buttons, 120, 10), "Reset") { count = 0 }

		text := fmt.tprintf("%v", count)
		size := k2.measure_text(text, 120)
		k2.draw_text(text, k2.rect_middle(screen) - size / 2, 120, k2.BLACK)

		k2.present()
		free_all(context.temp_allocator)
	}

	k2.shutdown()
}
```

^[Each `rect_cut_*` call shrinks the rect you pass by pointer, so the order of the calls decides the layout. Here the second button is placed to the right of the first.]

## Generated sound effect

Makes a short beep from raw samples. Space plays it. The higher the mouse, the higher the pitch.^[Pitch also changes the speed, so higher beeps are shorter.]

```odin
package beep

import k2 "karl2d"
import "core:math"
import "core:slice"

main :: proc() {
	k2.init(640, 360, "Beep")

	RATE :: 44100
	samples: [RATE / 5]f32

	for &s, i in samples {
		t := f32(i) / RATE
		fade := 1 - f32(i) / f32(len(samples))
		s = math.sin(t * 440 * math.TAU) * fade * 0.3
	}

	clip := k2.load_audio_clip_from_bytes_raw(slice.to_bytes(samples[:]), .Float32, RATE, .Mono)

	for k2.update() {
		if k2.key_went_down(.Space) {
			height := f32(k2.get_screen_height())
			pitch := 2 - 1.5 * clamp(k2.get_mouse_position().y / height, 0, 1)
			k2.play_audio_clip(clip, pitch = pitch)
		}

		k2.clear(k2.BLACK)
		k2.draw_text("Press Space", {20, 20}, 40, k2.WHITE)
		k2.present()
	}

	k2.destroy_audio_clip(clip)
	k2.shutdown()
}
```

^[The clip keeps its own copy of the samples. The fade to zero avoids a click at the end of the sound.]

## Pixel art with a render texture

Draws at 160×90 and scales up by the largest whole number that fits.^[Whole-number scaling keeps every art pixel the same size. The leftover space shows as black bars, and a window smaller than 160×90 crops the picture.]

```odin
package pixel_art

import k2 "karl2d"
import "core:math"

WIDTH :: 160
HEIGHT :: 90

main :: proc() {
	k2.init(960, 540, "Pixel art", options = {window_mode = .Windowed_Resizable})

	canvas := k2.create_render_texture(WIDTH, HEIGHT)
	k2.set_texture_filter(canvas.texture, .Point)

	for k2.update() {
		k2.set_render_texture(canvas)
		k2.clear(k2.DARK_BLUE)
		x := 80 + f32(math.sin(k2.get_time())) * 60
		k2.draw_circle({x, 45}, 10, k2.ORANGE)
		k2.draw_text("Tiny!", {4, 4}, 10, k2.WHITE)
		k2.set_render_texture(nil)

		screen := k2.get_screen_size()
		scale := max(1, math.floor(min(screen.x / WIDTH, screen.y / HEIGHT)))
		size := k2.Vec2 {WIDTH, HEIGHT} * scale
		pos := (screen - size) / 2

		k2.clear(k2.BLACK)
		source := k2.get_texture_rect(canvas.texture)
		k2.draw_texture_fit(canvas.texture, source, k2.rect_from_pos_size(pos, size))
		k2.present()
	}

	k2.destroy_render_texture(canvas)
	k2.shutdown()
}
```

## Paint and save a screenshot

Hold the left mouse button to paint. S saves `painting.png` (desktop).^[The file goes to the working directory and replaces any existing `painting.png`.]

```odin
package paint

import k2 "karl2d"
import "core:slice"

main :: proc() {
	k2.init(640, 360, "Paint")

	canvas := k2.create_image(640, 360)
	k2.image_fill(canvas, k2.WHITE)
	tex := k2.load_texture_from_image(canvas)

	for k2.update() {
		if k2.mouse_button_is_held(.Left) {
			m := k2.get_mouse_position()
			k2.image_fill_rect(canvas, {m.x - 4, m.y - 4, 8, 8}, k2.BLACK)
			k2.update_texture(tex, slice.to_bytes(canvas.pixels), k2.get_image_rect(canvas))
		}

		k2.clear(k2.WHITE)
		k2.draw_texture(tex, {})

		if k2.key_went_down(.S) {
			shot := k2.load_image_from_screen()
			k2.save_image_to_file(shot, "painting.png", .PNG)
			k2.destroy_image(shot)
		}

		k2.present()
		free_all(context.temp_allocator)
	}

	k2.destroy_texture(tex)
	k2.destroy_image(canvas)
	k2.shutdown()
}

```

^[Fast mouse movements leave gaps, because one square is stamped per frame. The whole image is uploaded again on each painted frame, which is simple but wasteful for large canvases.]

## Shader

A fragment shader that fades colors in and out, using the default vertex shader. The same GLSL works on every backend.^[Karl2D compiles it for each backend. The `in` names match the outputs of the default vertex shader.]

```odin
package shader_pulse

import k2 "karl2d"

FRAGMENT :: `
uniform sampler2D tex;
uniform float seconds;

in vec2 frag_texcoord;
in vec4 frag_color;

out vec4 final_color;

void main() {
	float pulse = 0.6 + 0.4 * sin(seconds * 3.0);
	vec4 c = texture(tex, frag_texcoord) * frag_color;
	final_color = vec4(c.rgb * pulse, c.a);
}
`

main :: proc() {
	k2.init(640, 360, "Shader")

	source := string(FRAGMENT)
	compiled, errors, compiled_ok := k2.compile_shader_from_bytes(
		k2.DEFAULT_VERTEX_SHADER,
		transmute([]u8)source,
		context.temp_allocator,
	)

	if !compiled_ok {
		panic(k2.format_shader_compile_errors(errors, "Shader failed to compile"))
	}

	shader, load_error, loaded := k2.load_shader(compiled)

	if !loaded {
		panic(load_error)
	}

	seconds := shader.constant_lookup["seconds"]

	for k2.update() {
		k2.clear(k2.BLACK)
		k2.set_shader_constant(shader, seconds, f32(k2.get_time()))
		k2.set_shader(shader)
		k2.draw_rect({220, 80, 200, 200}, k2.ORANGE)
		k2.set_shader(nil)
		k2.present()
		free_all(context.temp_allocator)
	}

	k2.destroy_shader(shader)
	k2.shutdown()
}
```

^[The shader affects only what is drawn between `set_shader(shader)` and `set_shader(nil)`.]

## Gamepad and touch

The left stick or a finger moves the dot. The bottom face button changes its color and rumbles while held.^[This reads gamepad 0 only. With several fingers down, the last touch in the list wins.]

```odin
package gamepad_and_touch

import k2 "karl2d"
import "core:math/linalg"

main :: proc() {
	k2.init(800, 600, "Gamepad and touch")

	pos := k2.Vec2 {400, 300}

	for k2.update() {
		color := k2.WHITE

		if k2.is_gamepad_active(0) {
			stick := k2.Vec2 {
				k2.get_gamepad_axis(0, .Left_Stick_X),
				k2.get_gamepad_axis(0, .Left_Stick_Y),
			}

			// ignore small stick drift
			if linalg.length(stick) > 0.2 {
				pos += stick * 300 * k2.get_frame_time()
			}

			held := k2.gamepad_button_is_held(0, .Right_Face_Down)
			if held { color = k2.RED }
			rumble: f32 = held ? 0.5 : 0
			k2.set_gamepad_vibration(0, rumble, rumble)
		}

		for touch in k2.get_touches() {
			pos = touch.position
		}

		k2.clear(k2.DARK_GRAY)
		k2.draw_circle(pos, 30, color, segments = 32)
		k2.present()
	}

	k2.shutdown()
}
```

^[The `0.2` dead zone checks the length of the whole stick vector, so it behaves the same in every direction.]

## Aim and shoot

The barrel follows the mouse. Click to fire.

```odin
package aim_and_shoot

import k2 "karl2d"
import "core:math"
import "core:math/linalg"

Bullet :: struct {
	pos, vel: k2.Vec2,
}

main :: proc() {
	k2.init(800, 600, "Aim and shoot")

	cannon := k2.Vec2 {400, 300}
	bullets: [dynamic]Bullet

	for k2.update() {
		dir := k2.get_mouse_position() - cannon
		angle := math.atan2(dir.y, dir.x)

		if k2.mouse_button_went_down(.Left) {
			append(&bullets, Bullet {cannon, linalg.normalize0(dir) * 500})
		}

		k2.clear(k2.DARK_GRAY)

		// loop backwards so that removing a bullet skips none
		for i := len(bullets) - 1; i >= 0; i -= 1 {
			b := &bullets[i]
			b.pos += b.vel * k2.get_frame_time()
			k2.draw_circle(b.pos, 6, k2.YELLOW)

			if !k2.point_in_rect(b.pos, {0, 0, 800, 600}) {
				unordered_remove(&bullets, i)
			}
		}

		k2.draw_rect({cannon.x, cannon.y, 60, 16}, k2.LIGHT_BLUE, origin = {0, 8}, rotation = angle)
		k2.draw_circle(cannon, 20, k2.BLUE, segments = 32)
		k2.present()
	}

	delete(bullets)
	k2.shutdown()
}
```

^[`origin = {0, 8}` puts the pivot at the middle of the barrel's left end. `unordered_remove` is fast but changes the order of the bullets, which does not matter here.]

## Particles with additive blending

Hold the left mouse button to make sparks. Overlapping sparks add up and glow.

```odin
package particles

import k2 "karl2d"
import "core:math/rand"

Particle :: struct {
	pos, vel: k2.Vec2,
	life: f32,
}

main :: proc() {
	k2.init(800, 600, "Particles")

	particles: [dynamic]Particle

	for k2.update() {
		dt := k2.get_frame_time()

		if k2.mouse_button_is_held(.Left) {
			for _ in 0..<5 {
				vel := k2.Vec2 {rand.float32_range(-100, 100), rand.float32_range(-200, 0)}
				append(&particles, Particle {k2.get_mouse_position(), vel, 1})
			}
		}

		k2.clear(k2.BLACK)
		k2.set_blend_mode(.Additive)

		for i := len(particles) - 1; i >= 0; i -= 1 {
			p := &particles[i]
			p.life -= dt

			if p.life <= 0 {
				unordered_remove(&particles, i)
				continue
			}

			p.vel.y += 300 * dt
			p.pos += p.vel * dt
			k2.draw_circle(p.pos, 6, k2.color_alpha(k2.ORANGE, u8(p.life * 255)))
		}

		k2.set_blend_mode(.Alpha)
		k2.present()
	}

	delete(particles)
	k2.shutdown()
}
```

^[`life` goes from 1 to 0 over one second and also sets the alpha, so sparks fade out. Set the blend mode back to `.Alpha` before drawing anything that should not glow.]

## Text input

Type a name. Backspace deletes and Enter confirms.

```odin
package text_input

import k2 "karl2d"
import "core:fmt"
import "core:strings"

main :: proc() {
	k2.init(640, 360, "Text input")

	name := strings.builder_make()
	done := false

	for k2.update() {
		if !done {
			for r in k2.get_typed_runes() {
				if r >= 32 && r != 127 { strings.write_rune(&name, r) }
			}

			if k2.key_went_down(.Backspace, allow_repeat = true) { strings.pop_rune(&name) }
			if k2.key_went_down(.Enter) { done = true }
		}

		k2.clear(k2.DARK_BLUE)
		label := done ? "Hello" : "Name"
		k2.draw_text(fmt.tprintf("%v: %v", label, strings.to_string(name)), {40, 150}, 48, k2.WHITE)
		k2.present()
		free_all(context.temp_allocator)
	}

	strings.builder_destroy(&name)
	k2.shutdown()
}
```

^[Use `get_typed_runes` for text, not key presses, because it follows the keyboard layout. `allow_repeat` lets a held Backspace keep deleting.]

## Zoom and pan

The mouse wheel zooms toward the cursor. Drag with the right button to pan.

```odin
package zoom_and_pan

import k2 "karl2d"

main :: proc() {
	k2.init(800, 600, "Zoom and pan")

	camera := k2.Camera {zoom = 1}

	for k2.update() {
		if wheel := k2.get_mouse_wheel_delta(); wheel != 0 {
			before := k2.screen_to_camera(k2.get_mouse_position(), camera)
			camera.zoom = clamp(camera.zoom * (1 + wheel * 0.1), 0.25, 4)
			after := k2.screen_to_camera(k2.get_mouse_position(), camera)
			camera.target += before - after
		}

		if k2.mouse_button_is_held(.Right) {
			camera.target -= k2.get_mouse_delta() / camera.zoom
		}

		k2.clear(k2.DARK_GRAY)
		k2.set_camera(camera)

		for x in 0..<10 {
			for y in 0..<10 {
				color := (x + y) % 2 == 0 ? k2.LIGHT_GRAY : k2.GRAY
				k2.draw_rect({f32(x) * 100, f32(y) * 100, 100, 100}, color)
			}
		}

		k2.set_camera(nil)
		k2.present()
	}

	k2.shutdown()
}
```

^[Zooming toward the cursor works by finding the world point under it before and after the zoom, then moving `target` by the difference.]

## Looping sound

Space starts and pauses a hum. Up and down change its pitch.

```odin
package looping_sound

import k2 "karl2d"
import "core:math"
import "core:slice"

main :: proc() {
	k2.init(640, 360, "Looping sound")

	RATE :: 44100
	samples := make([]f32, RATE)

	for &s, i in samples {
		s = math.sin(f32(i) / RATE * 110 * math.TAU) * 0.3
	}

	clip := k2.load_audio_clip_from_bytes_raw(slice.to_bytes(samples), .Float32, RATE, .Mono)
	delete(samples)

	hum := k2.create_sound(clip, loop = true)
	pitch: f32 = 1

	for k2.update() {
		if k2.key_went_down(.Space) {
			if k2.sound_is_playing(hum) {
				k2.pause_sound(hum)
			} else {
				k2.play_sound(hum)
			}
		}

		if k2.key_is_held(.Up) { pitch += k2.get_frame_time() }
		if k2.key_is_held(.Down) { pitch -= k2.get_frame_time() }
		pitch = clamp(pitch, 0.5, 3)
		k2.set_sound_pitch(hum, pitch)

		k2.clear(k2.BLACK)
		k2.draw_text("Space: play or pause", {20, 20}, 40, k2.WHITE)
		k2.present()
	}

	k2.destroy_audio_clip(clip)
	k2.shutdown()
}
```

^[The clip is one second of a 110 Hz wave, a whole number of cycles, so it loops without a click. `destroy_audio_clip` also destroys the sound made from it.]

## Scrolling list

Scroll with the mouse wheel. A scissor rectangle hides the rows outside the box.

```odin
package scrolling_list

import k2 "karl2d"
import "core:fmt"

main :: proc() {
	k2.init(640, 480, "Scrolling list")

	box := k2.Rect {170, 90, 300, 300}
	scroll: f32

	for k2.update() {
		// 30 rows of 40 pixels, minus the visible height
		scroll = clamp(scroll - k2.get_mouse_wheel_delta() * 30, 0, 30 * 40 - box.h)

		k2.clear(k2.DARK_GRAY)
		k2.draw_rect(box, k2.WHITE)
		k2.set_scissor_rect(box)

		for i in 0..<30 {
			y := box.y + f32(i) * 40 - scroll
			k2.draw_text(fmt.tprintf("Item %v", i + 1), {box.x + 16, y + 6}, 28, k2.BLACK)
		}

		k2.set_scissor_rect(nil)
		k2.present()
		free_all(context.temp_allocator)
	}

	k2.shutdown()
}
```

^[The scissor rectangle is in screen coordinates. Turn it off with `nil`, or everything drawn afterwards is clipped too.]

## Works on desktop and web

Use `init` and `step` so the same file builds both ways. Build for web with `odin run karl2d/build_web -- .`^[The web build calls `init`, `step` and `shutdown` by name and does not run your `main`, so put all setup in `init`. The other examples need the same split before they can be built for web.]

```odin
package web_ready

import k2 "karl2d"

pos: k2.Vec2
speed: k2.Vec2

main :: proc() {
	init()
	for step() {}
	shutdown()
}

init :: proc() {
	k2.init(800, 600, "Bouncing ball")
	pos = {400, 300}
	speed = {220, 170}
}

step :: proc() -> bool {
	if !k2.update() { return false }

	pos += speed * k2.get_frame_time()
	screen := k2.get_screen_size()
	if (pos.x < 20 && speed.x < 0) || (pos.x > screen.x - 20 && speed.x > 0) { speed.x = -speed.x }
	if (pos.y < 20 && speed.y < 0) || (pos.y > screen.y - 20 && speed.y > 0) { speed.y = -speed.y }

	k2.clear(k2.LIGHT_BLUE)
	k2.draw_circle(pos, 20, k2.DARK_BLUE, segments = 32)
	k2.present()
	return true
}

shutdown :: proc() {
	k2.shutdown()
}
```

^[`pos` and `speed` are globals so that they survive between calls to `step`. Checking the direction of `speed` as well as the position stops the ball from getting stuck at an edge.]
