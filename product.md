# Fridge Chef — Product Design Doc

**Author:** PM TBD
**Status:** Draft v0.1
**Last updated:** June 5, 2026
**One-liner:** Turn the random ingredients in your fridge into a holographic, custom recipe and a dreamy, Y2K-style photo of the finished dish.

---

## 1. The user & the moment

Who is this for, and what are they doing/feeling **right before** they open the app?

- **Who:** A young web enthusiast, K-pop fan, or net-nostalgic student who loves retro-futurism and wants to cook with their random ingredients.
- **When:** It's late evening in their room, soft neon lights on. They are hungry, sitting in front of their screen or holding their phone, looking at a half-empty fridge, wanting to whip up a comforting meal with retro-futuristic style.
- **Why now:** Existing cooking apps are dry, corporate, and minimalist. This user wants a cooking utility that feels alive, nostalgic, and visually stunning—matching their Y2K Dreamcore aesthetic.

## 2. The contract (I/O)

- **Input:** A chrome text window where they type their ingredients (e.g. "eggs, stale bread, leftover cabbage").
- **Output:** A custom recipe and an iridescent, Y2K-dreamcore styled photo of the food served in a floating chrome-frame window.
- **The loop:** Open app &rarr; input ingredients in the chrome window &rarr; tap "COOK!" &rarr; watch the download progress bar reach 100% &rarr; download the recipe and view the sparkly food image.

## 3. The magical moment

> "i typed in 'leftover rice and an egg' and a chrome popup window slid open with a glowing holographic fried rice recipe and a pixel-art-decorated photo that looked like it was from a classic 2000s anime ad-break ✦"

## 4. Scope: what we ARE building (v1)

- A single-screen Y2K desktop-inspired web UI with a holographic gradient background and subtle sparkle overlay.
- Input panel styled as a classic Windows 98/Y2K-era frosted glass Chrome Window.
- Loading state utilizing a "Download... 76%" progress bar window with pixel typography.
- Backend API generating recipe JSON and Y2K Dreamcore styled dish images via Imagen.
- Responsive mobile layout preserving Chrome Window layouts.
- Client-side persistence of the current recipe via `localStorage`.

## 5. Scope: what we are NOT building

- **No settings or layout customization** — the theme is fixed Y2K Dreamcore.
- **No user database or login** — client-side local session only.
- **No recipe history list** — users can screenshot the chrome popups to save recipes.
- **No dietary preference selectors** — users can type preferences directly in the text input box.
- **No social integration** — private tool designed for screenshot sharing.

## 6. The signature detail

The AI's personality is **✦ cyber-chef ✦**, a digital culinary companion from a 2003 millennium-mall desktop. The voice combines ALL CAPS status labels (`DOWNLOADING RECIPE...`) with soft, sparkly lowercase messages (`✦ welcome back to the kitchen ✦`). The dish photos are generated with soft pastel glow, holographic lighting, and subtle anime line outlines.

## 7. Success: how we know it worked

- **Primary:** &ge;35% of users who generate a recipe take a screenshot (detected via user return rate within 5 days to generate another).
- **What we're NOT measuring:** Session duration; we want them out of the app and cooking.

## 8. Open questions

- [ ] How do we balance text contrast against the holographic gradient background for accessibility?
- [ ] Will the image generation latency (typically 4-6s) break the aesthetic if the progress bar waits too long?

## 9. Handoff

- **For UX:** The overlap of the download dialog window over the main ingredients input window is the core design motif—nailing this placement is critical.
- **For Eng:** Imagen prompts must include the Y2K Dreamcore base modifiers to output matching iridescent, pastel-shaded dish visuals.
