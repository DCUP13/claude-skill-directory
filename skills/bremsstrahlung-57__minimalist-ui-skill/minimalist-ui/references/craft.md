# Visual craft

Design at three distances. From across the room, look for silhouette and color. At reading distance, check type and grouping. Up close, look for care in the symbols, edges, image crops and controls. If all the character lives in a single oversized word, develop the surrounding world.

## Translate a visual reference

Study the qualities the user likes. Look at the light, image depth, lettering, materials and the way an ordinary object becomes memorable. Borrow relationships and draw fresh forms for the actual subject. Keep brand marks, exact layouts and signature illustrations with their owners.

- **Illustrated shop window.** Stage a real object in a playful scene. Let a hand-drawn line leave the image and become a small category illustration. Move from that wide scene to crisp product cutouts and a close texture crop. Keep purchase controls familiar.
- **Space-age travel print.** Use a low horizon, a tiny familiar object for scale and sweeping shapes that suggest speed. Set a compact destination name against the largest quiet plane. Echo the angle of travel in directional icons. A close crop on a phone should still convey the scale.
- **Airbrushed record sleeve.** Shape a luminous object with a narrow rim of light, a softer reflected color and a deep shadow. Place it against a matte field. Carry that light into the selected track or the edge of a dial. Leave text sharp.
- **Industrial hi-fi.** Set brushed metal against dark enamel. Use flush keys, recessed tracks and a bright index mark where a value changes. Draw ticks at real intervals. Keep the light source consistent on every raised and inset edge.

These are starting points. Choose a visual source tied to the brief. A site can feel futuristic through scale, materials and perspective alone. Avoid adding spacecraft, stars, chrome lettering or grid floors by reflex.

## Type as shape

Set the actual title, longest name, smallest label and a real paragraph together. Look at width, x-height, punctuation and the shape of the line endings. Choose from available fonts and check fallback rendering. A narrow face can make a long exhibit name feel like a poster. A broad geometric face can give a short word the presence of a physical object. A sturdy serif can carry both a publication's name and its reading voice. Use fixed-width figures for changing values without forcing the whole page into monospace.

- For display text, tune size against its container. Use a bounded fluid size and check the awkward middle widths. Try text-wrap: balance on short headings. Avoid hard line breaks that leave an isolated word on phones.
- Keep body lines around 45–75 characters where practical. Smaller text needs contrast and space. Avoid tiny tracked capitals as a universal label style.
- Align by visible edges. A round initial or inset image may need a small optical correction. Check that zoom and translated text still fit.

### Audition real fonts

Compare the same title and control row in plausible faces at equal **visible letter height**. Look for the feature that makes the subject come alive. A pair of near-identical sans faces rarely earns the extra download. One family with expressive widths or optical sizes may cover the whole range.

| Desired character | Display candidate | Companion and reason |
| --- | --- | --- |
| Sweeping, optimistic signage | A wide geometric face such as Archivo Expanded | Source Sans 3 keeps smaller labels open and compact |
| Warm, illustrated editorial | Fraunces with its soft curves | A restrained sans such as Public Sans leaves room for the irregular strokes |
| Compressed poster lettering | Barlow Condensed in a heavy weight | A regular-width Barlow keeps the same shapes legible in controls |
| Precision equipment | Space Grotesk for short names | IBM Plex Mono for measured values, proportional text for instructions |

Treat names as examples. Check project fonts, available weights, supported scripts and permitted sources first. Use a real available face or a suitable fallback. Verify the rendered font actually loaded. Check currency, accents, ambiguous digits and punctuation. Adjust tracking for the chosen size, especially when capitals crowd. Avoid fake bold, stretched glyphs and downloaded fonts used for a single tiny label.

## Color relationships

Choose the mood and light before the accent. Decide which color occupies the most area, which anchors text and shapes, and which should catch the eye in small amounts. The most saturated color can sit inside the artwork while controls use a deep, quieter hue.

- **Near neighbors** such as petrol, blue-green and pale sea glass make a continuous atmosphere. Separate planes with lightness. A small warm note can identify the current selection.
- **Opposing temperatures** such as burnt vermilion and cool blue give a print-like vibration. Let one dominate. Darken or soften its partner where they touch to prevent shimmering edges on letters and icons.
- **Tonal materials** can share a hue. Distinguish matte, translucent and polished parts through the width and contrast of the highlights. Give neutrals a trace of the scene's light.

For example, try a large apricot paper field (#FFE0B8), aubergine ink (#301934), a vermilion illustration (#E94B29) and a deep teal selection (#005857) with white lettering. Keep vermilion away from small text here. Derive a fresh relationship for the project.

Use OKLCH when useful to vary lightness and chroma independently. Check the rendered result in grayscale for hierarchy, then in color for competing accents. Test disabled, focused and selected controls against their actual neighbors. Rebalance luminous details on dark backgrounds so thin marks stay distinct.

## A material source for color and geometry

Look for a relationship you can reproduce, even with system fonts and flat CSS. These examples illustrate different levels of intensity.

- **Printed sleeve.** Take the darkest ink and lightest paper from the cover. Enlarge a fragment of its artwork beyond the trim of the image area. Repeat the print color in the active track. Leave the track list untextured.
- **Molded equipment.** Use the silhouette and radius of the actual device on its drawing. Give movable parts a contrasting finish. A fine inset edge can explain where a slider travels. Keep surrounding text on a plain field.
- **Public signage.** Use a broad color field for a destination and tightly aligned times. Reserve high contrast for the next departure and a distinct symbol for disruption. Repeating one strong horizontal alignment can replace dozens of boxes.
- **Scientific plate.** Let a detailed illustration sit in generous negative space. Connect labels to actual features. Show a different scale on selection if the source supports it. Drop leader lines and use a keyed list if labels collide.

Sample colors from real artwork when available. Separate the art palette from semantic colors for warnings and controls. Test the weakest text over the brightest and darkest parts of a crop. If contrast depends on a fragile overlay, move the text onto a stable surface.

## Media and negative space

Decide what must stay visible before setting aspect ratio. Reserve image dimensions. Use contain for whole products and cover for scenes that tolerate cropping. Set object-position per image when needed. At phone width, crop around the same subject or change the relationship between image and text. Protect faces, hands, labels and product edges.

When no suitable image exists, use actual material at a different scale. A single letterform can demonstrate a typeface. A route can be drawn from stops in the correct order. A quote can open an interview if it is present in the source. Don't fill a missing image slot with arbitrary orbit lines, gradient blobs or a fake chart.

## Rhythm and density

Make the gap within a group noticeably smaller than the gap between groups. Give a repeated list a stable scan line. Align prices by their last digit. Put units next to values or in a shared header. Keep the most important comparison visible at once. For sparse pages, concentrate the content around a deliberate edge. Empty space should connect or separate recognizable groups.

Check the transition into the next section. If each section restarts with a small uppercase label, a large heading and a sentence, remove the repeated introductions and let the next item begin directly. If a large blank band pushes useful content out of sight, remove fixed viewport heights before shrinking type.

## Edit the words in context

- “Explore our carefully curated collection” above a visible collection can usually disappear.
- “Get started” becomes “Book a seat” when that is what happens. If the next step is only choosing a time, say “See times”.
- A field labelled “Email” rarely needs “Enter your email address”. Keep a consequence such as “We'll send the receipt here” when true and useful.
- Keep real track numbers, rankings, instructions and order identifiers. Remove numbering that merely fills a margin.
- If a control needs a paragraph to explain it, try a clearer label, placement or native control first.
