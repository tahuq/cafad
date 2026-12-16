# cafad design notes

These design notes explain why cafad keeps its exposure guard report sorted, small and free of runtime dependencies.

Goal: exposure guard for image metadata. Non-goals: anything beyond that.

- Results sorted before printing.
- Works offline; nothing to install.
- XMP and IPTC can hold conflicting values for the same field, so this case is handled explicitly.
