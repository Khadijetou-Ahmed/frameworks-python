from app import create_app
from app.services import seed

app = create_app()

with app.app_context():
    seed()  # données fictives au premier lancement

if __name__ == "__main__":
    app.run(debug=True)
