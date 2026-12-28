---
title: Examples
description: Small, complete Karl2D programs for movement, drawing, cameras, images, audio and shaders in Odin.
project: Karl2D
order: 2
version: beta-2026-12
updated: 2026-12-28
source: https://github.com/karl-zylinski/karl2d/tree/master/examples
---

Each example is a complete program that needs no asset files. Put Karl2D in a `karl2d` subfolder, save one example as `game.odin` and run `odin run .`. The procedures used here are described in the Overview. Karl2D is no longer maintained, and these were written against its code from 2026-12-27.

The official [examples folder](https://github.com/karl-zylinski/karl2d/tree/master/examples) has larger programs.

## Move and collide

Arrow keys or WASD move the player. Touching the coin moves it.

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

## Shapes and outlines

Outlines are drawn inside the shape unless you pass another `Outline_Placement`.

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

## Sprite animation from an image

Builds a two frame sprite sheet in memory, uploads it and plays it. Space flips the sprite.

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

## Follow camera with a fixed view height

The world is always 360 units high, whatever the window size. The text is drawn without the camera.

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

## Buttons and layout

Splits the screen with the `rect_cut_*` helpers. `ui_button` is experimental.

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

## Generated sound effect

Makes a short beep from raw samples. Space plays it. The higher the mouse, the higher the pitch.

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

## Pixel art with a render texture

Draws at 160×90 and scales up by the largest whole number that fits.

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

Hold the left mouse button to paint. S saves `painting.png` (desktop).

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

## Shader

A fragment shader that fades colors in and out, using the default vertex shader. The same GLSL works on every backend.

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

## Gamepad and touch

The left stick or a finger moves the dot. The bottom face button changes its color and rumbles while held.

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

## Works on desktop and web

Use `init` and `step` so the same file builds both ways. Build for web with `odin run karl2d/build_web -- .`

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
