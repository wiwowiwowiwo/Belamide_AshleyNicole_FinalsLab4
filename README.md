# Week 16 Remote Command Center

A TryzonGuild computer-shop command center: a headless Django JSON endpoint and a Tkinter desktop window that calls it with `requests`. Built for PC15 Python Programming 2 w/ Lab, Week 16: API Integration (Desktop-to-Web Communication).

## Features

* Headless Django view `status(request)` that returns a Python dict with `JsonResponse` (no HTML)
* Endpoint connected in `command/urls.py` and included from `tryzon_project/urls.py`: `GET /api/status/`
* Tkinter window (`client.py`) that calls the endpoint with `requests.get()` and shows the values in three cards
* `response.status_code` is checked (200) before `.json()` is called
* Failed requests are handled with `try/except` (server unreachable, timeout, bad response), so a stopped server does not crash the window
* Refresh button and an optional auto-refresh every 10 seconds
* Extra: a styled Django page at `/dashboard/` that shows the same data
* Emerald, cream, and gold design with a silk-style header and footer
* No database models and no login. The numbers are sample data in `views.py`

## Built with

* Python
* Django
* requests
* Tkinter
* Pillow (only for the logo and the silk effect in the Tkinter window)

## How to run

1. Clone or download this repository.
2. Install the libraries:

```
pip install -r requirements.txt
```

3. Start the Django server (first terminal):

```
python manage.py runserver
```

4. Check the endpoint in your browser: http://127.0.0.1:8000/api/status/
5. Start the Tkinter window (second terminal):

```
python client.py
```

If the server is not running, the window shows "Server unreachable" instead of crashing.

## Sample JSON response

```
{
  "status": "online",
  "shop": "TryzonGuild",
  "orders_today": 21,
  "open_repairs": 7,
  "low_stock_items": 4
}
```

## Project structure

```
command/
    templates/
        dashboard.html
    static/command/logo.png
    urls.py
    views.py
tryzon_project/
    settings.py
    urls.py
screenshots/
client.py
logo.png
logo.ico
manage.py
requirements.txt
```

## Author

Ashley Nicole Belamide, 3.8 BSIT
