set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate
python make_sample.py
python manage.py setup_demo