# Component decisions

Choose the simplest element that communicates the action at rest. Match existing project components and use native semantics.

- Navigation uses real destinations, a visible current location and keyboard access. Give repeated navigation a skip link. Keep the main route reachable on phones.
- Headings name useful groups. Use lists for sequences and collections. Let repeated items share a label when it applies to all of them.
- Links navigate. Buttons act. Make the likely next action easy to find without making every section end in a button. Keep hover geometry stable and destructive actions unambiguous.
- Use radio groups for one choice, checkboxes for independent options and pressed buttons for toggles. Indicate selection through shape, text or marks as well as color. Keep focus separately visible.
- Reserve tabs for switching related panels in place. Preserve arrow-key navigation and selected state. Use links for destinations.
- Group fields by the decision they support. Use persistent labels, correct input types and autocomplete. Associate errors and help with the field. Keep entered values on failure.
- For a repeating collection, test one open list before building cards. A surface helps when independent items contain several related actions or need a consistent image boundary. Avoid nested click targets.
- Use semantic table headers and aligned figures for comparisons. Put wide tables and code in their own accessible overflow regions. Keep values and commands copyable.
- Show charts alongside the relevant values or a text alternative. Use a shared scale for comparisons and label the baseline. Never use invented values to complete a graphic.
- Use an existing accessible overlay or native dialog with a name, close control, Escape and focus return. Keep frequent actions in place if a dialog would interrupt the task.
- Reserve room for persistent controls at their actual wrapped size, including mobile safe areas. Avoid fixed controls when an inline action is equally reachable.

See [interaction states](interaction-states.md) for keyboard behavior, pending work and recovery.

## Iconography

Choose the visual language of the icons alongside the type. Compare an arrow, search lens, close mark and one subject-specific symbol beside real labels. Heavy rounded letters can support blunt terminals and broad curves. Narrow technical lettering may suit precise joins and cut corners. Small utility symbols still need familiar silhouettes.

- **Distinguish roles.** Use familiar action icons for controls, expressive pictograms for categories, and richer spot illustrations where there is room for storytelling. A shop might use a simple bag for checkout and an illustrated folded scarf for a silk collection. Avoid putting a generic icon beside every heading.
- **Keep a family resemblance.** Reuse the project's icon set if it fits. For original SVGs, share a viewBox, stroke weight, caps, joins, corner treatment and optical size. Use currentColor for interface marks. Avoid mixing unrelated library defaults, text arrows and emoji. A filled variant can deliberately show selection.
- **Correct by eye.** On a 24-unit grid, try a 20-unit drawing area and a stroke near 2 units. Compare at the actual output size. A circle may need to extend past a square's edge. A play triangle often looks centered slightly to the right. Align with the visible letters beside it. Simplify fine lines for small sizes.
- **Design the action.** Give a small mark a generous hit area. Keep labels visible for unfamiliar actions. Name icon-only buttons accessibly, hide redundant SVGs from assistive technology and expose pressed or expanded state. A saved item might change from an outline to a filled bookmark, with the same footprint and a clear focus ring.

## Carry the idea through the page

Work on the elements that already belong. Pick details that reinforce each other without making every surface equally ornate.

| Element | Opportunity | Check |
| --- | --- | --- |
| Masthead and navigation | Tune the wordmark spacing, draw a compact mark for tight widths, give the current destination a distinctive silhouette | Keep navigation recognizable and indicate the current page semantically |
| Collection | Pair an expressive category drawing with consistent product views. Vary scale between a featured item and a comparison row | Keep names and prices easy to scan without hover |
| Gallery | Compose a sequence from whole object to material close-up. Let a thumbnail edge or crop mark identify the current view | Provide buttons and keyboard access alongside swiping |
| Button or switch | Echo a physical key with a thin highlight and an inset pressed edge, or use a crisp flat shape cut from the artwork | Preserve label contrast and dimensions in every state |
| Range or playback control | Adapt the handle, playhead and active track to the instrument. Place the changing value near the hand | Preserve native keyboard behavior and a usable touch area |
| Empty result or confirmation | A small original drawing can acknowledge the moment alongside a useful next action | Keep error recovery immediate and free of visual distraction |
| Page ending | Finish an illustration, repeat a small maker's mark or let a final image meet the page edge | Keep real contact and navigation links easy to find |

On a phone, preserve the most recognizable detail. Simplify a drawing, reframe a crop or use the compact mark before removing the visual identity. Check that the controls still look related when labels wrap.
