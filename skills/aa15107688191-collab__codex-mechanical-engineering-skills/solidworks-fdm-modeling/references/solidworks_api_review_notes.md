# SolidWorks API Review Notes

Common macro risks:

- Relying on fragile face or edge selection by screen coordinates.
- Mixing inches and millimeters.
- Assuming feature names from a different SolidWorks language or template.
- Skipping rebuild status checks.
- Running destructive operations on the user's only file copy.

Prefer parameterized sketches, named features, and clear manual inspection steps.
