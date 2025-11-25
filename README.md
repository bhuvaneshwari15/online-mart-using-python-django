# online-mart-using-python-django

It explains:

✔ What is missing
✔ How to recreate the virtual environment
✔ How to install requirements
✔ How to regenerate migrations
✔ How to run the Django project
✔ How to handle static files

- `venv/` (Python virtual environment)
- `migrations/` folders
- `__pycache__/`
- `static/image` files
- `media/` files
- `.pyc` compiled files
- Extra generated files from dependencies

None of these affect the logic of the project — they can all be regenerated.

---

## 🔧 1. Recreate a Virtual Environment

### Windows:
```bash
python -m venv venv
venv\Scripts\activate
````

### macOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 📦 2. Install Dependencies

If your project came with a `requirements.txt`, run:

```bash
pip install -r requirements.txt


## 🏗 3. Regenerate Django Migrations

Because migrations were removed, you must recreate them:

```bash
python manage.py makemigrations
python manage.py migrate
```

If you get errors like *“No such table”*, run migrations fresh.

---

## 👤 4. Create a Superuser (Admin Panel)

```bash
python manage.py createsuperuser
```

---

## 🚀 5. Run the Development Server

```bash
python manage.py runserver
```

The site will be available at:

```
http://127.0.0.1:8000/
```

---

## 🖼 6. Restore Static Files (Optional)

If your project uses static files:

```bash
python manage.py collectstatic
```

Files will be stored in the directory defined in your `settings.py`
(often `staticfiles/` or `static/`).

---

## 🧪 7. Running API or Custom Commands

You can test your APIs using:

```
http://127.0.0.1:8000/api/
```

Or run custom Django commands:

```bash
python manage.py <command>
```

