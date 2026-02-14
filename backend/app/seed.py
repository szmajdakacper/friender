from sqlalchemy.orm import Session
from app.models import Interest, User
from app.auth import hash_password

SEED_INTERESTS = [
    # Sport
    ("Piłka nożna", "Sport"),
    ("Koszykówka", "Sport"),
    ("Bieganie", "Sport"),
    ("Siłownia", "Sport"),
    # Gry
    ("Gry komputerowe", "Gry"),
    ("Gry planszowe", "Gry"),
    ("Szachy", "Gry"),
    ("Gry karciane", "Gry"),
    # Muzyka
    ("Rock", "Muzyka"),
    ("Pop", "Muzyka"),
    ("Hip-hop", "Muzyka"),
    ("Muzyka klasyczna", "Muzyka"),
    ("Granie na instrumencie", "Muzyka"),
    # Technologia
    ("Programowanie", "Technologia"),
    ("AI / Machine Learning", "Technologia"),
    ("Gadżety", "Technologia"),
    ("Cyberbezpieczeństwo", "Technologia"),
    # Film / Seriale
    ("Filmy akcji", "Film / Seriale"),
    ("Seriale", "Film / Seriale"),
    ("Anime", "Film / Seriale"),
    ("Dokumenty", "Film / Seriale"),
    # Podróże
    ("Backpacking", "Podróże"),
    ("City break", "Podróże"),
    ("Góry", "Podróże"),
    ("Plaża", "Podróże"),
    # Jedzenie
    ("Gotowanie", "Jedzenie"),
    ("Kawa / Herbata", "Jedzenie"),
    ("Street food", "Jedzenie"),
    ("Weganizm", "Jedzenie"),
    # Sztuka
    ("Fotografia", "Sztuka"),
    ("Rysowanie", "Sztuka"),
    ("Czytanie książek", "Sztuka"),
    ("Pisanie", "Sztuka"),
]


SEED_USERS = [
    {
        "email": "anna@example.com",
        "username": "anna_k",
        "password": "test1234",
        "bio": "Miłośniczka gór i kawy. Programuję w Pythonie, a weekendy spędzam z plecakiem.",
        "age": 25,
        "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=anna_k",
        "interests": ["Bieganie", "Programowanie", "Góry", "Kawa / Herbata", "Fotografia"],
    },
    {
        "email": "marcin@example.com",
        "username": "marcin_dev",
        "password": "test1234",
        "bio": "Frontend developer, gracz i fan anime. Szukam kogoś do co-opa!",
        "age": 28,
        "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=marcin_dev",
        "interests": ["Programowanie", "Gry komputerowe", "Anime", "AI / Machine Learning", "Street food"],
    },
    {
        "email": "kasia@example.com",
        "username": "kasia_rocks",
        "password": "test1234",
        "bio": "Gram na gitarze, chodzę na siłownię i gotuję wegańskie posiłki.",
        "age": 23,
        "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=kasia_rocks",
        "interests": ["Rock", "Granie na instrumencie", "Siłownia", "Gotowanie", "Weganizm"],
    },
    {
        "email": "tomek@example.com",
        "username": "tomek_t",
        "password": "test1234",
        "bio": "Szachista, backpacker i fan dokumentów przyrodniczych.",
        "age": 30,
        "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=tomek_t",
        "interests": ["Szachy", "Backpacking", "Dokumenty", "Czytanie książek", "Góry"],
    },
    {
        "email": "ola@example.com",
        "username": "ola_photo",
        "password": "test1234",
        "bio": "Fotografka i podróżniczka. Kocham city break i street food.",
        "age": 26,
        "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=ola_photo",
        "interests": ["Fotografia", "City break", "Street food", "Seriale", "Hip-hop"],
    },
    {
        "email": "piotr@example.com",
        "username": "piotr_cyber",
        "password": "test1234",
        "bio": "Cyberbezpieczeństwo to moja pasja. Poza pracą — planszówki i piłka nożna.",
        "age": 27,
        "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=piotr_cyber",
        "interests": ["Cyberbezpieczeństwo", "Gry planszowe", "Piłka nożna", "Gadżety", "Filmy akcji"],
    },
    {
        "email": "zuzia@example.com",
        "username": "zuzia_art",
        "password": "test1234",
        "bio": "Rysuję, piszę i czytam. Szukam kogoś kreatywnego do rozmów o sztuce.",
        "age": 24,
        "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=zuzia_art",
        "interests": ["Rysowanie", "Pisanie", "Czytanie książek", "Muzyka klasyczna", "Kawa / Herbata"],
    },
    {
        "email": "jakub@example.com",
        "username": "jakub_fit",
        "password": "test1234",
        "bio": "Biegam maratony, gram w kosza i eksploruję kuchnię świata.",
        "age": 29,
        "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=jakub_fit",
        "interests": ["Bieganie", "Koszykówka", "Siłownia", "Gotowanie", "Plaża"],
    },
]


def seed_interests(db: Session) -> None:
    if db.query(Interest).count() > 0:
        return
    for name, category in SEED_INTERESTS:
        db.add(Interest(name=name, category=category))
    db.commit()


def seed_users(db: Session) -> None:
    seed_emails = [u["email"] for u in SEED_USERS]
    existing = db.query(User.email).filter(User.email.in_(seed_emails)).all()
    existing_emails = {e[0] for e in existing}

    for data in SEED_USERS:
        if data["email"] in existing_emails:
            # Update avatar_url for existing seed users
            user = db.query(User).filter(User.email == data["email"]).first()
            if user and not user.avatar_url:
                user.avatar_url = data.get("avatar_url", "")
            continue
        user = User(
            email=data["email"],
            username=data["username"],
            hashed_password=hash_password(data["password"]),
            bio=data["bio"],
            age=data["age"],
            avatar_url=data.get("avatar_url", ""),
        )
        db.add(user)
        db.flush()
        for interest_name in data["interests"]:
            interest = db.query(Interest).filter(Interest.name == interest_name).first()
            if interest:
                user.interests.append(interest)
    db.commit()
