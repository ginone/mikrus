# McMarcin's

Toy Streamlit burger-order app for a family gathering.

Kitchen password: `TRUSTMEIAMACOOK`

## Commands

From `mcmarcins/`:

| Command                   | Where      | What                                                  |
| ------------------------- | ---------- | ----------------------------------------------------- |
| `make upload`             | local      | rsync project to mikr.us (`frog03`, SSH port `10617`) |
| `make install`            | VM / local | `poetry install`                                      |
| `make run PORT=20617`     | local      | foreground Streamlit (dev)                            |
| `make start PORT=20617`   | VM         | background daemon (`0.0.0.0`, survives SSH logout)    |
| `make stop`               | VM         | stop daemon                                           |
| `make restart PORT=20617` | VM         | stop + start                                          |
| `make prune`              | VM / local | delete `data/orders.db` (orders reset)                |
| `make logs`               | VM         | `tail -f` daemon log                                  |

`PORT` defaults to `20617`. Example: `make start PORT=18051`.

`make help` lists the same targets.

Typical VM flow:

```bash
make upload          # on your laptop
ssh -p 10617 frog@frog03.mikr.us
cd /home/frog/mcmarcins
make install         # first time / after deps change
make start PORT=20617 # then you can log out
```
