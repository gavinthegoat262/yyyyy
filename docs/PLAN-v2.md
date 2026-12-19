# VOID CROWN v2 plan (plain English)

Goal: make the game work on phones, and look 3D (Unity-style) with a bold comic-hero look. All characters stay ORIGINAL (own names, shapes, colors).

## How
- Keep the game rules exactly as they are (2D logic: x, y). Only the picture changes: js/render.js is replaced by a Three.js (3D) renderer. The camera looks at the arena from the side with a slight angle, so it feels 3D but plays the same.
- Characters are built from simple 3D shapes (low-poly): capes, glowing chest emblems, thick colored outlines, rim lighting, soft shadows. Korvax is a huge armored figure with a floating void crown.
- Mobile: on-screen joystick (left), buttons Jump / Attack / Special (right), three hero-swap buttons on top. Canvas fills the screen, landscape friendly, no page scrolling/zoom. HUD scaled for small screens.
- Three.js loads from cdnjs.cloudflare.com (works on GitHub Pages and the claude.ai page).

## Split
- Nova: touch controls (js/touch.js writes into G.keys using the same key codes), fullscreen/resize logic in game.js, keep render hook G.render(ctx,s) -> G.render3d(s) switch.
- Forge: balance pass (target 60-90s win with swaps), mobile-friendly tuning (slightly larger hitboxes/forgiving), no contract changes.
- Pixel: js/render3d.js (Three.js scene, models, camera, lights, particles, HUD overlay in DOM/canvas), css for mobile, index.html script tags.

## Votes (record in docs/meeting-log.md, one line each: `**Name:** VOTE 1=A, 2=B, 3=A`)
1. Camera: A) side view with slight 3D tilt (recommended, same gameplay) / B) full third-person free-roam 3D (big rewrite).
2. Mobile controls: A) joystick + 3 buttons / B) swipe gestures.
3. Look: A) comic-hero low-poly with outlines and glow / B) realistic-style materials.
Majority wins. Boss (coordinator) breaks ties.
