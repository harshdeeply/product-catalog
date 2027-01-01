# Product Catalog

A Django project for searching products by description and filtering them by category and tags.

## Setup

Requires Python 3.10 or later. On Windows, activate with `.venv\Scripts\activate`.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata sample_data
python manage.py runserver
```

Open http://127.0.0.1:8000/ for the product page.

To use the admin at http://127.0.0.1:8000/admin/, first run `python manage.py createsuperuser`.

Run the tests with `python manage.py test`.

## Code layout

- `catalog/models.py`: models, and the search and filter queries on `ProductQuerySet`
- `catalog/forms.py`: validation of the query string
- `catalog/views.py`: the product page
- `catalog/admin.py`: admin setup for entering data
- `catalog/fixtures/sample_data.json`: 5 categories, 10 tags and 20 products
- `catalog/tests.py`: tests

## Assumptions and notes

- Each product has one category and any number of tags.
- A category cannot be deleted while products use it.
- Search looks for the exact phrase, ignoring case, in the description only. It does not search product names.
- Selecting several tags shows products that have **all** of them by default, so each filter narrows the results. A switch changes this to **any** of them.
- An invalid category, tag or match option in the URL shows an error and no products.
- SQLite ignores case only for ASCII characters. PostgreSQL would also handle accented letters.
- The sample data was submitted through the Django admin's add forms by a script, then exported with `dumpdata`.
- The settings are for local development, not production.

## AI use

An AI coding assistant was used for the code, tests, sample data and this README.
I directed the work, design, project setup, chose which features to include and added styling.
