<div align="center">

# SensCritique2Letterboxd (s2l) 🍿📊

A script to export your movies from [SensCritique](https://senscritique.com) to [Letterboxd](https://letterboxd.com).

(It also works for _private_ members!)

Supports: <b>watched</b> items (with <i>ratings</i>, <i>watched date</i>, <i>reviews</i>) and <b>watchlist</b>

![Screenshot](assets/screenshot.png)

</div>

## Installation

Install the package with:

```bash
pipx install s2l
```

## Usage

| Argument             | Type    | Default         | Description                                                                                                                                                           |
| -------------------- | ------- | --------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--interactive`/`-i` | `bool`  | `False`         | Interactive mode                                                                                                                                                      |
| `--username`/`-u`    | `str`   | `None`          | Username (unused if interactive mode)                                                                                                                                 |
| `--output`/`-o`      | `str`   | `output.csv`    | Output CSV path                                                                                                                                                       |
| `--add_tv`           | `bool`  | `False`         | **Optional**: Add TV shows (unused if interactive mode)                                                                                                               |
| `--add_reviews`      | `bool`  | `False`         | **Optional**: Add reviews (unused if interactive mode)                                                                                                                |
| `--watchlist_only`   | `bool`  | `False`         | **Optional**: Export watchlist only (unused if interactive mode)                                                                                                      |
| `--user_agent`       | `str`   | `"Mozilla/5.0"` | **Optional**: User agent to use when request                                                                                                                          |
| `--delay`/`-d`       | `float` | `5`             | **Optional**: Number of seconds to wait between each batch download to avoid rate limit (decrease for a faster execution, increase to make sure you avoid rate limit) |
| `--debug`            | `bool`  | `False`         | **Optional**: Enable debug logs                                                                                                                                       |

The simplest and recommended usage is to run the following command

```bash
s2l --interactive
```

Once it's done, just [import](https://letterboxd.com/import/) your CSV ✨.

<details>
<summary>If you want to use the Command-line interface (CLI) instead, read the following.
</summary>

### CLI

Please replace `{USERNAME}` with your username.

#### Watched

To export your movies:

```bash
s2l --username {USERNAME} --output movies.csv
```

If you also want to add your TV shows, please run:

```bash
s2l --username {USERNAME} --output movies.csv --add_tv
```

Finally if you want add your reviews:

```bash
s2l --username {USERNAME} --output movies.csv --add_reviews
```

#### Watchlist

To export the movies you _want_ to watch (named "Watchlist" on Letterboxd):

```bash
s2l --username {USERNAME} --output watchlist.csv --watchlist_only
```

</details>

## Development

You can spawn a shell with all dependencies with the following method

```bash
uv venv
```

If you use `nix`, we provide the `uv` package to increase reproducibility.
