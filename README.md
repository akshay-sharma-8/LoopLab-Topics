# LoopLab

A local practice workspace for 10 array problems, 21 optional exercises and your own questions. Everything in the browser, including fonts, the editor and icons, is bundled in this folder.

## [Download LoopLab ZIP](https://github.com/akshay-sharma-8/LoopLab-Local/archive/refs/heads/main.zip)

1. Extract the whole ZIP and open the extracted folder. No Git, npm or pip installation is needed.
2. Install Python 3.9 or newer. For Java exercises also install a full JDK 17 or newer with `java` on your PATH.
3. Start LoopLab from the extracted folder.

| System | Start |
| --- | --- |
| macOS | Run `bash Start.command` in Terminal |
| Windows | Double-click `Start.bat` or run `py -3 server.py` |
| Linux | Run `python3 server.py` |

Open http://127.0.0.1:8765 if the browser doesn't open automatically. Keep the terminal open and press Ctrl+C to stop. Only run code you trust. Submissions run on your computer.

If port 8765 is busy, use `python3 server.py --port 8787`. Use `--no-browser` to prevent automatic opening. Always open the local server address, not index.html. On Linux the same Python command works.

## Add questions

Stop any older LoopLab server with Control+C. Keep the same browser and address to see your old drafts.
For a new library with all 31 built-in exercises, run this once (it also starts LoopLab).

```sh
python3 server.py --add all
```

**In the browser** click the terminal icon beside Problems. Select **+ Add 3** for one topic or **Add all 21** for every remaining question. You can type `add strings`, `add all`, `new`, `import` or `list` in the question terminal. It handles library commands only.

**In a second Terminal tab**, use the same project directory. Run one command at a time.

```sh
python3 questions.py list
python3 questions.py add strings
python3 questions.py add hashing
python3 questions.py add search
python3 questions.py add sorting
python3 questions.py add stacks
python3 questions.py add math
python3 questions.py add window
python3 questions.py add all
python3 questions.py new
python3 questions.py import examples.json
```

Reopen **Problems** to refresh from disk. Filter by topic or search by title. Duplicate titles are skipped, so running a command twice is safe. Custom titles cannot use names reserved by built-in problems.

### Write your own problem

1. Choose **Add → New question**. Name your topic or choose an existing one. Enter a unique title, description and optional hint.
2. Choose a single input type (integer, integer array or string) and the return type (also supports boolean). Enter up to 15 distinct tests and correct answers. Use plain text for strings, JSON arrays like [3,4] for arrays, and true or false for booleans. Strings are limited to 500 printable ASCII characters. Integers must fit signed 32-bit range.
3. Choose **Save & open**. Both Java and Python receive a Solution class and a solve method. The first three tests appear as examples. Submit checks all stored tests. Extra tests added under Run are for practice and do not change Submit.
4. For bulk imports, use **Import JSON** with a copy of examples.json. Supported type keys are array, int, str and bool (return only). The file can contain one object or a list of up to 50, under 180 KB in the browser. No scripts are imported. Edit your JSON before importing. This version is add-only and skips duplicate titles.

Pack selections and custom questions persist in `~/.looplab/questions.db`. Back up this file when the app is stopped. Solution drafts and progress are stored in your browser. Keep both when moving the project.

## Practice

- Click **Problems** to choose an exercise. The first Java draft is a sample Second Largest Element attempt. It deliberately retains the duplicate-maximum bug for practice. The reset control gives you a blank starter.
- Pick Java or Python next to **Code**. Keep the supplied Solution class and method signature. You may add helpers. Do not add a package or a main method. Use return values, except for the in-place exercises, where you modify nums directly. Printing goes to Console in Results.
- **+** adds a case. Enter a JSON integer array like `[5, 5, 3, 2]` and a separate target or k when requested. For built-in packs, expected outputs are computed automatically. On your own questions, enter the expected output for each new test. You can edit the examples, restore each example, or delete added cases. Each exercise supports up to 15 cases and each array supports up to 500 signed 32-bit integers.
- **Run** (Cmd+Enter or Ctrl+Enter) tests all current cases. **Submit** checks the original examples plus extra edge cases, independent of your edits. Expand each result for inputs, expected answers and actual answers. Time includes startup and compilation. The tests check outputs only. They do not enforce time complexity, memory complexity or algorithm restrictions.
- Drafts, bookmarks, custom cases, progress and the latest 40 submissions are stored in this browser for the address you use. Changing ports, switching browsers, clearing browser data or using private mode may hide or remove saved work.
- The clock starts or pauses when clicked. Reset it in settings. Drag dividers to resize or double-click to restore. Esc moves focus out of the code editor.

## Personal use only

This app runs submitted code directly on your computer under your account. Use only trusted code. It is not a security sandbox. Do not share the server, expose it to the network, or run it with administrator privileges. It listens on the loopback interface. Each run uses a temporary directory with a time limit of 5 seconds for Python and 20 seconds for Java. Excessive console output stops the run. Java uses source-file compilation, so errors may reference Main.java and include generated lines. Only standard-library code is supported by default.

## Files

- server.py handles local requests and runs Python and Java.
- problems.py contains the exercise definitions and expected-value logic. It contains spoilers.
- dist contains all frontend files. Third-party licenses are in licenses.
- smoke_test.py checks the local HTTP handler, example cases, validation, and both language runtimes without starting a network listener. Run with `python3 smoke_test.py`.
