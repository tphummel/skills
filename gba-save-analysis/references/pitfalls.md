# Mistakes already made, and how they were caught

Read before decoding. Each of these produced plausible, wrong output.

## Decoding

| What went wrong | Caught by | Lesson |
|---|---|---|
| Constitution showed 260 (a signed byte read as unsigned) | Looking over the built page | Check signedness; add a range check to `verify.py` |
| Packed convoy read as 16-bit values (a 63-use sword) | Implausible values | Assert uses do not exceed the maximum |
| Character table off by one entry | Names not matching screens | Check the first and a late entry |
| Difficulty "Easy" in a game without it | The file-select screen | Do not carry one game's rules to its sequel |
| Ranking tables assigned in the wrong order | The in-game ranking screen | Table order is not obvious; read the screen |
| A total inferred from a shown percentage (83 tracks, really 69) | Counting the list in game | Read totals from the ROM, do not back-solve them |
| An array with exactly 191 entries looked like mission flags; it was pointers | Reading the game's code | A matching count is not proof |
| A unit given the wrong name (two name tables) | Running the game | Find which table the game uses |
| A save-editor label repeated for bytes that were something else | ROM records and monsters with known traits | Community notes are leads |
| "Days left to take a quest" was a countdown to removal | Travelling in the emulator | Watch a value change before naming it |
| An item guessed to be a character from a job number | The ROM | Do not guess identities |

## Testing and tooling

| What went wrong | Lesson |
|---|---|
| Upload tool failed for every save (number joined as text) while `verify.py` passed | Test the tool in a browser |
| Title menu's default entry resumed a suspended battle | It only spent a scratch copy, which is why scratch copies matter |
| Screenshot steps behaved differently between games | Start every capture from power-on and look at each image |
| Map screen blank at the save's location | Move a throwaway copy elsewhere for the picture, and say so |
| zsh read `$b:static` as a modifier | Write `${b}:static` in `git show` |
| A patch script assumed a variable that did not exist | Run the decoder right after patching, on each branch |
