---
name: minimalist-ui
description: "Design and implement distinctive websites and app interfaces with minimal or expressive retro-futurist art direction. Use for new pages, visual redesigns, or generic-looking layouts that need stronger typography, composition, imagery and interaction. Also supports terminal themes, ASCII and generative backgrounds on request. Respect existing brands and skip unrelated logic changes."
license: MIT
---

# Minimalist UI

Keep the task simple and the visual world rich. On an open creative brief, lean toward expressive retro-futurism. Give the eye something to discover up close as well as a strong shape from across the room. A poster can be loud, a timetable dense, a checkout quiet. Let the subject decide which. The skill should leave no recognizable page template.

## Find the design in the brief

Inspect the actual route, content, assets, components, styling and build setup. Trace what a visitor comes for, what they need to see first and what they can do next. Preserve working flows, real copy, brand constraints and the project's stack. For a small edit, follow the surrounding design and stay local.

For an open design brief, privately sketch two plausible first screens in words. Change the **dominant object and how the eye moves** between them. Swapping colors, corners or fonts doesn't count. Choose the stronger one against the real content, available media and phone layout. Implement one unless asked for alternatives. Keep this reasoning out of the page and skip a design preamble.

- Find a physical or visual source in the subject. Borrow a useful property. A film program can borrow the tall crop of a poster or the crossing rows of a screening schedule. Each suggests different navigation.
- Give retro-futurism a purpose. Pair a quality from an older medium with a capability of the web. A type specimen can stretch as the reader changes a real font axis. A transit board can keep the chosen departure in view as times update. A static print composition can be enough.
- Decide where to spend visual intensity. A large silhouette against open color, a tightly set headline beside a quiet column, or a dense field interrupted by a single selection can each carry a page. Leave supporting elements quieter.
- Carry the idea beyond the opening image. Look for a relationship between artwork, navigation, controls and small details. A broad curve in an illustration might return as a distinctive handle on a scrubber. Vary the scale and purpose of the echo. Avoid stamping the same motif on every element.
- Reuse type, navigation and interaction patterns within a product. Change the layout when the task changes. When making several independent sites, compare their outlines side by side.

If the direction is still generic, consult [composition studies](references/compositions.md). For task-specific tradeoffs see [page types](references/page-types.md).

## Build the view

Start with the thing people came for. Put the work, article, product, working tool or relevant decision in view immediately. A marketing hero, feature grid, dashboard summary and closing pitch each need a reason to exist. End when the visitor has what they need.

**Composition.** Place the largest real item first. Align smaller parts to an edge, baseline or interval it establishes. Group with proximity before drawing boundaries. Use cards for independent objects that benefit from containment. Let adjacent sections change pace with the material. Design the narrow version around the same intent, including the crop, reading order and reachable controls.

**Art direction.** Choose type by the shapes of actual words and numbers. Set display lines by eye at wide and narrow widths. Protect body rhythm and long names. Draw color from the source material and give it consistent jobs. Prefer a purposeful image, original graphic, or real product view over ornamental filler. If media is missing, compose with type, space and real content. Avoid invented screenshots and empty image frames. See [visual craft](references/craft.md) for concrete techniques.

**Details.** For a new visual identity or redesign, use [type, color and imagery](references/craft.md) and [icons and controls](references/components.md). Choose a display voice, a readable companion, a color relationship and a family of marks that belong together. Design the ordinary parts too, including the masthead, selected item, image treatment, small actions and the end of the page where present. Let illustration and tactile detail bring delight without requiring motion.

**Copy.** Cut anything that just announces the interface. Remove ornamental 01/02/03 labels, repeated eyebrows, heading subtitles that paraphrase the heading, generic slogans, fake status lights, decorative coordinates and instructions for obvious controls. Keep actual sequence, prices, dates, units, error recovery and help that changes a decision. Use the user's language. Preserve supplied facts and required text. Never fabricate social proof, availability or performance. Identify sample data when prototyping.

**Interaction.** Show the complete resting view immediately. Motion starts from a real cause and clarifies a change, such as a selected range moving. Default to stillness. Skip entrance choreography, scroll reveals, looping decoration, counters, hover lift and cursor tricks. Don't invent controls to make a static page seem interactive. Implement every presented action and the states the flow reaches. Keep focus and selection distinct. Honor reduced motion.

## Implementation resources

Use the project's conventions and existing dependencies. In an empty workspace, plain HTML and CSS are enough for a static page. [Starter](assets/starter.html) is optional document scaffolding. Replace its title, language and content. No bundled visual assets are required.

- For controls use [components](references/components.md) and [interaction states](references/interaction-states.md). For layout issues see [responsive layout](references/responsive-layout.md).
- Only for an explicit terminal look or existing use of the original kit, see [themes](references/themes.md), [example](references/example.html) and [component demo](assets/theme-lab.html). The kit's tokens.css, base.css and head.js carry strong global styling and saved preferences. Keep them out of unrelated designs.
- For requested ASCII, CRT or generative effects see [texture](references/texture.md). For framework integration see [stack adapters](references/stacks.md) after detecting the stack. Use only the matching recipe. Preserve existing theme behavior. Don't add appearance pickers, a canvas or persistent settings by default.

## Review the result

Render the actual page when possible. Inspect a wide screen, a narrow phone around 390px and the width where the layout changes. Fix what the render reveals.

- **Squint.** Is the first thing you see the thing that matters? If every box has equal weight, remove boundaries and change scale or spacing.
- **Swap the name.** Could this serve an unrelated business unchanged? Rework the main content, crop, navigation or interaction before adding decoration.
- **Look closer.** Cover the headline and main artwork. Does the remaining interface still feel designed for this subject? If it feels bare, refine the glyphs, crops, color relationships, selection states or material detail. If it feels busy, quiet competing accents and cut redundant copy. Keep details that give pleasure or character. Check below the fold and on phones.
- **Use it.** Complete the main flow by keyboard and at touch size. Check focus, long content, loading and failure where relevant. No clipped controls or page-wide overflow. Keep targets comfortably spaced, aim for at least 40px, and provide alternatives for hover and drag.
- Check supported themes and actual backgrounds. Aim for at least 4.5:1 for normal text, 3:1 for large text and essential control boundaries. Pair color with another cue. Keep text selectable, label fields and describe meaningful graphics. Hide decorative art from assistive technology.

Run relevant project checks. Report what was tested and any limits on visual or functional verification.
