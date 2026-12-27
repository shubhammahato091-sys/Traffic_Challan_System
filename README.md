# Traffic Speed Challan System

A browser-based system to register vehicles, generate traffic challans and view challan history.
Built with Python (standard library), HTML, CSS, JavaScript and CSV files.

## Features
- Register vehicles
- Generate a challan with a live fine preview
- Print a challan receipt
- Search challan history and see the total fine

## Fine rules
| Violation | Fine |
|---|---|
| Overspeeding | Rs. 1000 |
| Signal jump | Rs. 500 |

No challan is saved when there is no violation.

## Project files
- `app.py`: server, fine rules and CSV handling
- `index.html`: page, styles and JavaScript
- `vehicles.csv`: registered vehicles
- `challan.csv`: challan records

## How to run
1. Install Python 3.8 or newer.
2. Open a terminal in the project folder.
3. Run `python app.py`.
4. Open http://localhost:8001 in a browser.

## Limitations
- No login
- Runs on a single computer
- Challans cannot be edited or deleted from the page