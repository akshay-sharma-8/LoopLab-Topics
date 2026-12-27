<div align="center">

<img src="dist/mark.svg" width="56" alt="">

# LoopLab

**Practice Java and Python in your browser, with code running on your own computer.**

[**Download the ZIP**](https://github.com/akshay-sharma-8/LoopLab-Local/archive/refs/heads/main.zip) · [Try the online editor](https://looplab-topics-0rn7.onrender.com) · [Local setup](#local-setup) · [Troubleshooting](#troubleshooting)

</div>

Pick a coding problem, write a solution, and see exactly which inputs break it. LoopLab starts with **10 array problems**. Add 21 more exercises for free, or create your own.

![Missing Number solved in Java with all three test cases passing and an estimated time complexity of O(n log n)](docs/missing-number.png)

| What you can do | Online editor | Local app |
| --- | :---: | :---: |
| Read problems, write code, and save notes | ✓ | ✓ |
| See a time complexity estimate and growth chart | ✓ | ✓ |
| Run Java or Python and compare outputs | — | ✓ |
| Submit solutions and review attempts | — | ✓ |
| Install topic packs or create questions | — | ✓ |

Started online? Click **Export** and paste your solution into the local editor. The two versions store drafts separately.

## Local setup

### 1. Install Python

Install [Python 3.9 or newer](https://www.python.org/downloads/) even if you plan to solve problems in Java. Python starts the local app. The editor and its assets come in the ZIP, so you can practice offline without installing packages, Node.js, or a database.

| System | Where to type commands | Check your installation |
| --- | --- | --- |
| Windows | PowerShell | `py -3 --version` or `python --version` |
| macOS | Terminal | `python3 --version` |
| Linux | Terminal | `python3 --version` |

**For Java exercises only**, install a [JDK 17 or newer](https://adoptium.net/temurin/releases/). Open a new terminal and run `java --version` and `javac --version`. Both should report version 17 or higher. You can skip this step for Python exercises.

### 2. Get the project

[**Download LoopLab ZIP**](https://github.com/akshay-sharma-8/LoopLab-Local/archive/refs/heads/main.zip), extract the whole archive, and open **LoopLab-Local-main**. You should see `server.py`, `Start.bat`, `Start.command`, and the `dist` folder together.

<details>
<summary>Prefer Git? Clone the public repository instead.</summary>

```sh
git clone https://github.com/akshay-sharma-8/LoopLab-Local.git
cd LoopLab-Local
```

You are now in the project folder. Continue with the launch command for your system.

</details>

### 3. Start the app

**Windows** · Double-click **Start.bat** in the extracted folder. Alternatively, open PowerShell in that folder and run the following command. If you used `python --version` above, use `python server.py` instead.

```powershell
py -3 server.py
```

**macOS** · Open Terminal. If you extracted the ZIP into Downloads, run these commands. For a different folder, type `cd `, drag the folder into Terminal, press Enter, then run the second command.

```sh
cd ~/Downloads/LoopLab-Local-main
bash Start.command
```

**Linux** · Open a terminal in the folder containing `server.py` and run the following command. This also works on macOS.

```sh
python3 server.py
```

### 4. Open LoopLab

Your browser should open **[http://127.0.0.1:8765](http://127.0.0.1:8765)**. If it doesn't, open that link yourself. Keep the terminal open while practicing. Press **Ctrl+C** in the terminal to stop. Next time, repeat step 3.

> [!WARNING]
> Run only code you trust. Solutions run directly on your computer with your account's permissions. Keep the server local, use a regular user account, and avoid exposing it to the internet.

## Your first solution

![LoopLab showing a problem on the left, a Java solution on the right, and a failed test with expected and actual values below the editor](docs/practice.png)

**See the red test?** The sample code returns 5 for `[5, 5, 3, 2]`. Both 5s count as the same value, so the second-largest distinct number is **3**.

1. Open **Problems → Second Largest Element** and select **Python** beside **Code**.
2. Replace the editor contents with this solution. The exercise guarantees at least two distinct values.

```python
class Solution:
    def secondLargest(self, nums):
        largest = max(nums)
        return max(value for value in nums if value != largest)
```

3. Click **Run** or press **Ctrl+Enter** on Windows/Linux or **Cmd+Enter** on Mac. Expand a result to compare your answer with the expected value.
4. Under **Test cases**, click **+** and try `[-8, -2, -2, -5]`. The answer should be **-5**.
5. Click **Submit** to check the original examples and additional tests. Your edited cases only affect **Run**. Revisit past attempts in **Submissions**.

### Understand how your solution grows

![Complexity panel showing O(n log n) for the original sorting approach and a duplicate-value hint](docs/complexity.png)

The original Java example sorts the array, which typically takes **O(n log n)** time. The Python solution above scans the list twice. Double the input and it does roughly twice the work, so its time complexity is **O(n)**.

The **Complexity** tab estimates growth from patterns in your code. It can miss helper functions, recursion, or unusual loop bounds. **Results** shows actual elapsed time, including startup and compilation.

## Add more problems

Click **Add** beside **Problems**. Choose **+ Add 3** for one topic or **Add all 21** to reach 31 built-in exercises.

![Seven optional packs covering strings, hashing, binary search, sorting, stacks, math, and sliding windows](docs/library.png)

- **Create your own** with **Add → New question**. Give it a unique title, choose the input and output types, enter up to 15 tests with answers, then choose **Save & open**.
- **Import a set** with **Import JSON**. Use [examples.json](examples.json) as a template. Duplicate titles are skipped.
- **Review later** with bookmarks and per-problem notes. Use the stopwatch to time a practice session.

<details>
<summary>Manage questions from the terminal</summary>

Run these commands individually from the project folder. On Windows, replace `python3` with `py -3` or `python`. Reopen **Problems** to refresh the list.

```sh
python3 questions.py list
python3 questions.py add strings
python3 questions.py add all
python3 questions.py new
python3 questions.py import examples.json
```

Other pack names are `hashing`, `search`, `sorting`, `stacks`, `math`, and `window`. To install all packs and start the app in one step, stop the current server and run `python3 server.py --add all`.

</details>

## Troubleshooting

| What happened? | What to try |
| --- | --- |
| Python command missing | Reopen the terminal after installation. On Windows try `py -3` or `python`. On macOS and Linux use `python3`. |
| Cannot find `server.py` | Extract the ZIP first. Run `dir` on Windows or `ls` on Mac/Linux and check that the folder contains `server.py`. |
| The browser won't connect | Check that the terminal is still running. Open the address printed there. Opening `dist/index.html` directly skips the local server. |
| Port 8765 is busy | Run `python3 server.py --port 8787` or `py -3 server.py --port 8787` on Windows. Open [port 8787](http://127.0.0.1:8787). |
| I see Analyze instead of Run | You're in the online editor. Start the local app and open the address printed in the terminal. |
| Java won't run | Check that the full JDK is installed and both Java commands work. Restart LoopLab from a new terminal. Keep the supplied class and method names. |
| Time limit exceeded | Check for infinite loops or excessive printing. Python has 5 seconds per run and Java has 20 seconds. |
| My drafts disappeared | Use the same browser profile, address, and port as before. Private windows and different ports have separate storage. |

### Where your work lives

**In your browser** · Drafts, notes, bookmarks, progress, test cases, and the latest 40 submissions stay in the browser profile. Copy important solutions before clearing site data.

**On your computer** · Topic packs and custom questions live in `~/.looplab/questions.db` on macOS/Linux or `%USERPROFILE%\.looplab\questions.db` on Windows. Stop LoopLab before copying this file for backup. It does not include browser drafts.

<details>
<summary>Project files and tests</summary>

| File | Purpose |
| --- | --- |
| [server.py](server.py) | Starts the local app and runs solutions |
| [problems.py](problems.py) and [packs.py](packs.py) | Define exercises and expected results |
| [questions.py](questions.py) | Manages the question library |
| [dist](dist) | Contains the interface, editor, fonts, and complexity estimator |
| [licenses](licenses) | Includes third-party licenses |

Run `python3 -m unittest smoke_test test_questions` with a JDK installed to check both languages and the library. Contributors with Node.js can also run `node test_analysis.cjs` to check the estimator.

</details>
