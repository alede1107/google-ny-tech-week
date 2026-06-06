# Fridge Chef — UX Design Doc

**Designer:** UX TBD
**Status:** Draft v0.1
**Last updated:** June 5, 2026

---

## 1. The design bet

We are betting that a nostalgic, high-fidelity Y2K Dreamcore aesthetic (frosted glass chrome windows, holographic gradients, pixel-font system labels) will make a mundane kitchen utility feel incredibly magical and worth sharing. By framing the generated recipe and image in separate, overlapping desktop-style windows, we create a playful "new download" feeling that stands out from standard flat web applications.

## 2. The defining interaction

The transition from inputting ingredients to downloading the recipe must feel like opening a magic program in 2003.

> "User types their ingredients into the main Chrome window and clicks 'COOK!'. The main window goes semi-transparent. A small, secondary pop-up styled as a Y2K system download dialog window slides into the center. The header reads 'Download... 76%' in a pixel font, accompanied by a pulsing progress bar filling from left to right. Upon reaching 100%, the download dialog disappears with a soft chime sound effect. A larger Chrome window containing the final recipe and an iridescent, glowing dish image pops open overlapping the input window. A text label reading '✦ recipe loaded successfully ✦' fades in at the bottom. Feels like: downloading a rare skin or opening an anime music video program."

## 3. Screen inventory

v1 is a single-screen desktop portal containing multiple overlay window components.

- **Desktop Workspace Screen** — The canvas screen displaying the holographic gradient background, float-sparkle particles, and the active chrome windows.

## 4. Screen-by-screen specs

### Desktop Workspace Screen

**Purpose:** Host the interactive windows for input and recipe output.

**Layout & Visual Hierarchy:**
1. **Desktop Canvas** — Full viewport gradient background shifting from bubblegum pink to lavender to digital blue to aqua mint, covered with a soft sparkle particle overlay.
2. **Main Chrome Input Window** — A centered, frosted glass window:
   - Header bar: Shows title *"✦ net-chef.exe ✦"* in `VT323` pixel font, with `[X]` on the left and `[✨][📁]` on the right.
   - Text area: Bordered text input field for listing ingredients.
   - Action Button: Large chrome-textured button reading *"COOK!"* with neon magenta hover glow.
3. **Download Dialog Window** — Hidden by default. Pops up in center during generation:
   - Header bar: *"Download... 76%"*
   - Progress bar: Flat bar with neon cyan fill.
4. **Recipe Viewer Chrome Window** — Appears overlapping the input window after generation:
   - Header bar: *"✦ recipe_download.txt ✦"*
   - Left side: Round-cornered, glowing AI dish image with iridescent film effect.
   - Right side: Recipe content (Title in serif *Cormorant Garamond*, ingredients, instructions, and servings).

**States:**
- **Default / Empty:** Only the Main Chrome Input Window is visible in the center of the canvas. The text area contains the placeholder text: *"insert raw ingredients to begin download..."*
- **Loading:** Input window becomes 50% opaque. The Download Dialog window appears in the center, pulsing its progress bar.
- **Error:** A system popup window appears: *"!! SYSTEM HICCUP — connection lost in the kitchen"* with an "OK" button to dismiss.
- **Edge (Too Many Ingredients):** Input text area supports vertical scrolling; the layout height remains locked to prevent windows from overflowing the desktop viewport.

## 5. The user journey

The user opens the page. They are greeted by a shimmering, slow-moving pastel oil-slick background and a floating, frosted-glass window resembling Windows 98. They type: *"eggs, cabbage, bacon, mayonnaise"* and click the chunky chrome "COOK!" button.

A download window pops up: `Download... 45%`... then `88%`... and finally a soft sound chime triggers. A second, larger windows pops open directly on top of the input window. Inside, they see a beautiful, retro-anime styled photo of a savory pancake (Okonomiyaki) framed in chrome, with recipe text: *"✦ Grandma's Cyber-Okonomiyaki ✦"*.

They scroll the instructions within the recipe window as they cook, screenshotting the entire digital desktop to share on social media when done.

## 6. Component & visual notes

- **Typography:**
  - Display headers: `Cormorant Garamond` with subtle chromatic aberration shadows (red/cyan text shadow).
  - System/Labels: `VT323` pixel monospace for title bars, statuses, and counts.
  - Body text: `Inter` for recipe steps.
- **Color System:**
  - Background: Holographic gradient (`#FFB6E1`, `#C8B6FF`, `#B8D4FF`, `#B8F2E6`).
  - Borders: Dark indigo outline (`#4A4A6A`).
  - Frosted Windows: Semi-transparent white (`rgba(245, 245, 250, 0.6)`) with `backdrop-filter: blur(20px)`.
  - Accents: Neon Magenta (`#FF3DC7`) and Neon Cyan (`#3DDCFF`).
- **Motion:** Iridescent gradients animate slowly in the background. Windows bounce slightly when popping open.
- **Microcopy Voice:**
  - System status: ALL CAPS (`DOWNLOADING RECIPE...`, `READY FOR COOKING`)
  - Warm guidance: lowercase + sparkles (`✦ select ingredients ✦`, `!! try again ?`)

## 7. Accessibility & inclusion

- **Text Contrast:** Body copy is colored dark violet (`#2A1F4A`) on the frosted window backgrounds to ensure WCAG AA readability.
- **Tap Targets:** Button hit targets are at least 48px height with clear hover state transitions (neon magenta shadow).
- **Reduced Motion:** Respects `prefers-reduced-motion` media query to disable background gradient animations and window pop-up bounces.

## 8. What we are NOT designing

- **No Windows dragging or resizing** — positions are fixed for layout safety.
- **No File Explorer** — we only show the active input and result windows.
- **No desktop wallpapers or themes selector** — the Y2K theme is standard.

## 9. Open design questions

- [ ] Should we use a custom cursor (like a classic pixel arrow or sparkle trail)?
- [ ] Should we include a cassette/CD audio player button in the header bar for retro background music?

## 10. Handoff to engineering

The visual borders of the window are critical: `border: 1.5px solid #4A4A6A` with inset highlight borders (`inset 1px 1px 0 #FFF` and `inset -1px -1px 0 #8A8AA0`) to replicate the early 2000s beveled system look.
