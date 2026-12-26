# Laser Clinic Reservation

A desktop booking app for the front desk of a laser clinic. Bookings are organised by month and day, stored locally in SQLite, and can be backed up to Excel. The interface is in Persian (right-to-left).

Developed by [Mostafa Estaji](https://github.com/mostafaestaji85).

![Daily bookings](docs/day-view.png)

*All names and numbers in the screenshot are sample data.*

## Features

- Add and delete months
- Pick a day (1–31) and manage that day's bookings
- Add a client and edit any cell directly in the table
- Double-click a row to see the full record
- Sort by appointment time when a day is opened or refreshed
- Search clients by name across all months
- Back up everything to Excel and restore it

## Booking fields

| Field | Label in the app |
|---|---|
| Full name | نام و نام خانوادگی |
| Service | خدمات |
| Time | ساعت |
| Sessions | جلسات |
| Operator | اپراتور |
| Notes | توضیحات |
| Phone number | شماره تماس |
| Card payment | کارت |
| Cash payment | نقدی |
| Bikini area | بیکینی |

## Getting started

Requires Python 3.8 or newer.

```bash
git clone https://github.com/mostafaestaji85/laser-clinic-reservation.git
cd laser-clinic-reservation
pip install -r requirements.txt
python main.py
```

## Build a Windows executable

[PyInstaller](https://pyinstaller.org) packages the app into a single `.exe` that runs without Python installed. Build it on Windows, from the project folder:

```bash
pip install -r requirements.txt
pip install pyinstaller
pyinstaller --onefile --windowed --icon=icon.ico --name SecretaryApp --hidden-import openpyxl main.py
```

The result is `dist/SecretaryApp.exe`.

| Option | Purpose |
|---|---|
| `--onefile` | Produce a single executable |
| `--windowed` | Do not open a console window |
| `--icon` | Set the application icon |
| `--name` | Name of the executable |
| `--hidden-import` | Include the Excel reader used to restore backups |

## Where data is stored

`%APPDATA%\ReserveProgram\Reserve.db`. On systems without `APPDATA`, a `ReserveProgram` folder is created in the current directory.

Restoring a backup **replaces** all current data. Months that have no bookings are not included in backups.

## Project structure

```
main.py          Entry point
main_window.py   Months, days, bookings and search
dialogs.py       Add-client and details dialogs
database.py      SQLite storage and Excel backup/restore
config.py        Field labels and database name
style.py         Qt stylesheet
```

## Built with

Python · PyQt5 · SQLite · pandas · XlsxWriter

## Copyright

All rights reserved by Mostafa Estaji.

## Contact

**Mostafa Estaji**

- Email: [mostafa.estaji.85@gmail.com](mailto:mostafa.estaji.85@gmail.com)
- Telegram: [@MostafaEstaji](https://t.me/MostafaEstaji)
- GitHub: [mostafaestaji85](https://github.com/mostafaestaji85)

## AI assistance

This README was written with the help of AI. Elsewhere in the project, AI was used only to a limited extent, for tidying up the code structure and fixing a few bugs.
