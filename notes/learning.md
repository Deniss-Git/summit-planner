# Learning notes – Week 1

## Python
- `for r in regions` gives the item itself ("FR"), not its position. Use `regions[i]` only when you need the position.
- `except Exception as e:` then print `e`, so you see *why* it failed.
- `os.makedirs(folder, exist_ok=True)`: without `exist_ok=True`, the 2nd run crashes because the folder already exists.
- Style: `not x` instead of `x == False`, snake_case names, no brackets around `if` conditions, ALL_CAPS only for constants.
- `",".join(list)` glues strings with commas. Numbers need `map(str, list)` first.
- `","` inside `{}` of an f-string only works on Python 3.12+. Use `','` to be safe.
- See a function's parameters: hover / Ctrl+click / docs.python.org. Leading `_` = private.
- Save (Ctrl+S) before running or `git status`. Unsaved changes don't exist for Python or git.

## GitHub Actions
- Exit code 0 = green run, non-zero = red run.
- cron runs in UTC. Fields: minute hour day month weekday. `47 9 * * *` = every day 09:47 UTC. Avoid :00, when the queue is busy and runs start late.
- `workflow_dispatch` = the manual "Run workflow" button.
- `permissions: contents: write` lets the bot push. Without it the push is refused and the run goes red.
- `actions/checkout` copies the repo onto GitHub's empty machine.
- `setup-python` locks the Python version (3.12).
- Commit only if there are changes: `git commit` with nothing to commit exits with 1, so the run goes red.
- The bot pushes to GitHub, not to my PC. My PC gets the files with `git pull`.

## Git
- clone / pull / add / commit / push. Add only the file I changed.
- Always pull first. Push rejected as "behind" → `git pull --rebase`, then push.
- Branch = a separate line of commits.
- Git ignores empty folders.

## Math
- Learned how to solve derivates using the chain rule.

## 2026-12-05

### Baseline and accuracy
- Accuracy = share of days where the guess equals the real value: correct guesses ÷ all days.
- Always guessing level 2 on Mont-Blanc 2024/25 gives 48.4%. Levels 2 and 3 cover 200 of 215 days (93%), so a model that only says "2 or 3" can look good without being smart.

- `value_counts()` is already sorted, most common first, so no loop is needed to find the top value.

### Files
- A CSV is a plain-text table: one line per row, commas between columns, first line = column names. `,,` = an empty cell.
- You can't `import` from a Jupyter notebook: `.ipynb` is JSON, and notebook variables only live in that notebook's memory. Load the CSV again in each script.

### Git
- If GitHub has a newer commit, `git pull` after committing makes a merge commit and opens `MERGE_MSG` in VS Code → just close the tab. Pulling before committing avoids it.
- The LF→CRLF warning also shows for `.gitignore`. Harmless.

## 2026-12-06

### Scripts and imports
- A file name can't start with a digit for imports: `from 01_baseline import x` is a SyntaxError. Importing a script also runs all of it → just reload the CSV in each script.
- In a `.py` script, `df.head()` shows nothing. Only notebooks auto-display the last line → `print(df.head())`.
- `s.head` without `()` prints the method itself, not the rows.
- Relative paths like `data/...` are looked up from the folder you run the script from → run from the repo root.

### Missing values (NaN)
- NaN is a float meaning "missing", not the string `"NaN"`.
- `1 == 1.0` is True, but `NaN == NaN` is False → test with `pd.isna()` / `pd.notna()`.
- Divide only by the cases where a guess was possible.

```python
s = pd.Series([2, 3, 3])
s.shift(1)        # NaN, 2.0, 3.0  (values move down one row, first is missing)
```

### shift, loops, indexing
- `shift(1)` keeps the index and moves the values down one row. It shifts by row, not by date (the CSV misses 2025-02-04 and 02-05).
- `for a, b in x, y` loops over the tuple `(x, y)`: twice, whole lists each time. To walk two lists in step, use `zip()`:

```python
for today, yday in zip(real, guess):
    ...
```

- `for i in len(x)` fails (an int isn't iterable) → `for i in range(len(x))`.
- On a date-indexed Series, `s[0]` gives KeyError (pandas 3 treats `[]` as a label) → `s.iloc[0]` for position.

### Googling
- Search for the tool, not the task: "python loop over two lists at the same time".
- Test on a tiny example, then type it yourself.

### Git
- `git restore <file>` throws away local changes to a tracked file (VS Code: Discard Changes). It does nothing for untracked files.
- Add files by name, not `git add .`, so untracked files you don't want stay out.

### English
- "number of" for countable things (number of days), "amount of" for uncountable (amount of snow).
## 2026-12-07

### Functions
- A function takes whole inputs (e.g. two Series) and returns a result. Build the predictions outside, score them inside → one function grades every baseline.
- Variables made inside a function vanish when it ends. Only `return` gets a value out.
- Returning several values gives a tuple → unpack on its own line, in the same order:

```python
def accuracy(prediction, actual):
    ...
    return share, correct, total

share, correct, total = accuracy(guess, real)
```

- `f = accuracy` without `()` is the function itself, not its result ("cannot unpack non-iterable function object").
- "missing 1 required positional argument" = you passed fewer arguments than the function takes.
- Calculation functions return numbers; format them only when printing (a small separate function can print). A function that only prints returns `None`, so `print(f())` shows an extra `None`.
- `:.1%` formatting only works inside f-string braces: `f"{share:.1%}"`.

### pandas and loops
- `pd.Series(2, index=real.index)` makes a Series of 2s with the same index. `value_counts()` counts levels instead.
- `for a, b in x, y` unpacks each whole Series and crashes ("too many values to unpack") → use `zip(x, y)`.

### Git
- `git status` doesn't download anything, so "up to date" can be stale → always `git pull` first.

## 2026-12-10

### groupby
- `groupby()` can take one label per row (e.g. something made from the index), not only a column name.
- `index.month` gives plain numbers 1–12, so grouping by it puts January first, not November. `index.month.year` fails: numbers have no `.year`.
- `groupby([index.year, index.month])` gives a two-level index (MultiIndex). `index.to_period("M")` gives one key like `2024-11` that sorts in time order:

```python
monthly = df["risk_max"].groupby(df.index.to_period("M"))
print(monthly.mean())   # one average per month, Nov → Jun
print(monthly.size())   # number of days per month
```

- Printing a groupby object shows no table. Pick a column and run a calculation (`.mean()`, `.size()`).
- pandas prints the index name (e.g. `Month`) on its own line under the column names.

### Plotting (matplotlib)
- A plot is a chart drawn in its own window by matplotlib, not a table.

```python
import matplotlib.pyplot as plt
plt.plot(df.index, df["risk_max"])
plt.title("Danger level, winter 2024/25")
plt.xlabel("Date")
plt.ylabel("Danger level")
plt.show()
```

- Matplotlib can't draw pandas `Period` values ("TypeError: float() argument … not 'Period'"), but it handles real dates.
- No `import datetime` needed for pandas dates.

### Tools
- VS Code autocomplete doesn't show methods that only exist at runtime (e.g. `DatetimeIndex.to_period`). A missing suggestion doesn't mean the method doesn't exist → check the docs or `dir()`.

## 2026-12-13

### Numerical derivative (05)
- The slope of `f` at `x` ≈ `(f(x + h) - f(x)) / h` for a tiny `h`. Plain Python, no imports needed (Karpathy imports `math`, `numpy`, `matplotlib` only for plotting; `%matplotlib inline` works only in notebooks, in a `.py` use `plt.show()`).
- The function you pass in must be a real Python function, not a maths expression. Write `3*x`, not `3x`, and powers with `**` (`^` is bitwise XOR):

```python
def f(x):
    return (3*x + 2)**2
```

### `f` vs `f()`
- `f` is the function itself (the machine). `f(2)` runs it with 2 and gives back a number (64). `f()` runs it with no input → error, because `f` needs an `x`.
- `derivative(f, 2)` passes the machine, so `derivative` can run it at `x` and at `x + h` itself. `derivative(f(), 2)` crashes ("missing 1 required positional argument").

### Loops
- Clever one-line prints hide bugs; a plain `for` loop is easier to read and debug.
- Rounding to whole numbers when comparing results hides real differences (−5.99991 prints as −6). Show a few decimals: `print(f"{result:.4f}")`.
- `zip(a, b)` pairs items from two lists by position:

```python
for month, avg in zip(["Dec", "Jan"], [2.77, 3.00]):
    print(month, avg)
```

Video for zip: Corey Schafer, "10 Python Tips and Tricks For Writing Better Code", Zip chapter 8:52–13:02: https://www.youtube.com/watch?v=C-gEQdGVXbk&t=532s

## 2026-12-16

### Choosing `h` for the numerical derivative (05)
- `h` too big → you measure the average slope over the whole step, not the slope at `x`. With `h = 1` on `(3x+2)**2` the answer is off by exactly 9.
- `h` too small → floats only keep ~16 digits. `f(x+h) - f(x)` leaves mostly rounding garbage, and dividing by a tiny `h` blows it up. With `h = 1e-12` the answer is off by up to ~0.004.
- `h ≈ 1e-5` balances both. Same kind of trade-off as the learning rate in gradient descent: too big overshoots, too small has other problems.
- Give `h` a default instead of a global, so you can still try other values:

```python
def derivative(f, x, h=1e-5):
    return (f(x + h) - f(x)) / h

derivative(f, 2)         # uses h = 1e-5
derivative(f, 2, h=1)    # try a bigger step
```

## 2026-12-19

### Gradient descent (06)
- The learning rate is **not** the step size. The step is `learning_rate × slope`. Near the minimum the slope gets small, so the steps shrink by themselves.

```python
x -= learning_rate * slope   # one line works on both sides of the minimum
```

- Too big a learning rate overshoots the minimum and lands farther away, where the slope is steeper. The next jump is bigger again, so each jump grows (exponentially) → it diverges. In 06: lr 0.01 from x = 5 or −5 → −0.6667; lr 0.1 still converges while bouncing; lr 0.12 goes 5 → −7.24 → 6.96 → −9.51 …

### Fitting a line, y = wx + b (07)
- Two knobs (w, b) → two slopes. A **partial derivative** (symbol ∂) is the slope when you change only one knob and keep the other fixed.
- Compute **both** slopes first, then change both knobs. If you update w first, the slope for b is measured at the wrong place.
- MSE (mean squared error) is never negative, but its slope can be. The sign of the slope tells you which way to move.
- Same `h` lesson as 05: with `h = 0.001` the fit stayed visibly off (w 1.9980, b 1.0055); `h = 1e-5` gives w 2.0000, b 1.0001.
- In training the data (x, y) is fixed and the knobs (w, b) are the variables. You can take the derivative with respect to any letter you choose, even one that looks like a "constant" (m in y = kx + m).
- Chain rule with a bracket of several terms: (block)² → 2 · block · (slope of block). For one point, error = wx + b − y:
  - ∂/∂w of error² = 2 · error · x
  - ∂/∂b of error² = 2 · error
- Each point has its own slope. The MSE slope = average of the per-point slopes (sum them, then divide by the number of points):

```python
slope_w = 0
for x, y in zip(points_x, points_y):
    error = w*x + b - y
    slope_w += 2 * error * x
slope_w /= len(points_x)
```

## 2026-12-21

### Exact slopes (07)
- Floats almost never land on exactly 0, so never test them with `== 0`. In 07 the slopes never hit 0, so an early-stop `if slope == 0: break` never fired in 1000 rounds. If you need a stop rule, use "small enough": `abs(slope) < 1e-9`.
- "Skip the update if the slope is 0" is useless: `w -= lr * 0` already changes nothing.

### NumPy (07b)
- A NumPy array does maths on every item at once, no loop needed:

```python
import numpy as np
xs = np.array([1, 2, 3])
ys = np.array([3, 5, 7])
errors = w*xs + b - ys            # all errors in one line
slope_w = np.mean(2 * errors * xs)
slope_b = np.mean(2 * errors)
```

- Speed: on 308,448 rows one slopes pass took ≈ 32 ms with a loop vs ≈ 1.7 ms with NumPy → 1000 rounds ≈ 32 s vs ≈ 1.7 s (~18× faster).
- A variable stores a **value**, not a formula. Computing `error = mse(w, b)` once before the training loop keeps the old number (07b printed 57); call `mse(w, b)` again after training to see the new score.

### Why square the errors (MSE)
- Squaring stops + and − errors from cancelling each other out.
- It punishes big misses much more than small ones (off by 3 → 9, off by 1 → 1).
- It gives a smooth U-shape whose slope shrinks near the bottom, so gradient descent slows down by itself. `abs()` gives a V: the slope stays the same size right up to the minimum.
- Training only needs the slopes. MSE is the score you report, e.g. to compare the model with the raw forecast on training data and on data it never saw (08).

### Git / VS Code
- `git restore <file>` has no undo: the uncommitted changes are gone.
- After a pull moves files, the old VS Code tabs turn red (file gone). Close them with "Don't Save", or you'd write the old file back.

## 2026-12-23

### Reading and slicing the weather table (08)
- `usecols` picks which columns to load. If you also set `index_col`, that column must be in `usecols`, or pandas can't find it:

```python
df = pd.read_csv("data/weather_history.csv", usecols=["time", "temp_forecast", "temp_actual"],
                 index_col="time", parse_dates=True)
```

- `df[mask]` needs a list of True/False values (one per row). `df.loc[...]` already gives you rows, so don't put it inside `df[...]`.
- `.loc` date slices only work properly on **sorted** dates, and they include the end day (`df.loc["2025-01-01":"2025-12-31"]` includes 31 Dec). `weather_history.csv` is sorted by point, then time, so the dates repeat 12× and aren't sorted.
- Train/unseen split by year, no slicing needed:

```python
train = df[df.index.year < 2026]
unseen = df[df.index.year >= 2026]
```

### Checking a model honestly (08)
- Check the array lengths after a split (`len(xs)`). Building the "train" and "unseen" arrays from the full table gives no error, but the model has then seen the test data (data leak): the fit came out w 1.0372, b −1.3370 instead of w 1.0392, b −1.3802.
- The raw forecast is just the line w = 1, b = 0 (actual = forecast). So the baseline is scored with the same `mse()` function.
- RMSE = square root of MSE. It is back in the original unit (°C), so it's easier to read: MSE 7.27 °C² → RMSE ≈ 2.7 °C.
- Bigger x values give bigger slopes: on the real data the average temp_forecast² is 92.5 (07: 11), so lr 0.05 diverges there while lr 0.01 works.
