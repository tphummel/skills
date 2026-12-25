# Approaches that worked

| What was available | How the save was cracked |
|---|---|
| A complete decompilation with save structs | Read the structs and the writer routines; calibrate offsets against text markers |
| A decompilation whose save struct is still a placeholder | Follow the save and load routines in assembly, which copy each value to a fixed place |
| A decompilation of a sibling or another region | Start from the better one and confirm every size and checksum |
| Save editors and RAM maps only | Use them as leads, then ROM tables, then disassembly and experiments |

## Worth reusing

- **A writer routine** gives offsets and sizes even when fields are unnamed (suspend saves especially).
- **Padding:** decompiled structs may pad to four bytes where the raw layout is not obvious.
- **A save that is a copy of working memory:** published RAM addresses convert by subtracting the base address.
- **Stats against average:** base stats plus growth rate times level-ups. Level-ups after a promotion can come
  from recorded experience. The check is that units with no level-ups match their base stats.
- **Byte statuses** for the long tail: working data, likely purpose, unresolved.
- **Replays and ghosts:** play them back in the emulator and compare the inputs and the finishing time.
- **Compressed text** is often Huffman; decode it from the ROM to name things.
- **A map screen that is blank** where the save sits: move a throwaway copy elsewhere for the picture, and say so.
- **Several games on one engine:** shared code with one small per-game module.
