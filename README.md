# FPL transfer planner

A web page for planning your Fantasy Premier League transfers, captains and chips up to eight gameweeks ahead.

A script collects your squad and the latest FPL data and puts them into one file, `index.html`. Open it in your browser and start planning.

## What it shows

- **Each gameweek at a glance:** free transfers, hits and money in the bank, updated as you plan.
- **Your squad,** with each player's form, expected points and next six fixtures. Fixtures are coloured by FPL's difficulty rating, with home games in capitals.
- **A player finder.** Filter by position, price, name or club. Sort by fixtures, form, expected points, total points or points per £m.
- **Warnings** when you have more than three players from one club, or when your first Triple Captain or Bench Boost isn't planned yet. Those two expire at the Gameweek 19 deadline.

Your plan is saved in your browser, and it stays there when you refresh the data.

## Set it up

You need Python 3, Git and bash. The planner uses another project, [Professor xG](https://github.com/lycanthropekj/fplagent), to read FPL's data, so you download both. There's nothing else to install.

1. Get the code:

   ```bash
   git clone https://github.com/lycanthropekj/fplagent.git ~/fplagent
   python3 -m venv ~/fplagent/.venv
   git clone https://github.com/lycanthropekj/fpl-planner.git
   cd fpl-planner
   ```

2. Save your FPL team ID, using your own number here. It's in the address of your Points page on the FPL site.

   ```bash
   echo 1234567 > .team
   ```

3. In `build_data.py`, find `t["event"] != 14`. The 14 is the gameweek the author played a Free Hit. Change it to the gameweek you played yours, or to 0 if you haven't. Otherwise some selling prices can be wrong.

4. Build the page, then open `index.html`:

   ```bash
   ./build.sh
   ```

Run `./build.sh` again whenever you want fresh data. If Professor xG is in a different folder, use `FPLAGENT=/path/to/fplagent ./build.sh`.

## Open it on your phone (optional)

`serve.py` shows the page to other devices on your network, behind a login. Choose your own name and password:

```bash
echo "name:password" > .login
chmod 600 .login
python3 serve.py
```

Then go to `http://<your computer's address>:8765` on your phone. The connection isn't encrypted, so use it only on a network you trust, with a password you don't use anywhere else.

## Good to know

- Expected points are FPL's own projection, and cover only the next gameweek.
- Selling prices for players you buy in the plan assume their price doesn't change.
- After a planned Free Hit, the page keeps the Free Hit squad. In the real game, your old squad comes back.
- Your team needs to have played at least one gameweek.
- This is unofficial and not connected to FPL or the Premier League. It reads the same data as the FPL site, which can change without notice. Check FPL's terms before you use it.

Your team ID, login and finished page stay out of Git.
