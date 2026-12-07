BOT_MESSAGES = {
    "sr": {
        "welcome": (
            "Dobrodošli u <b>Serbian Property Hub</b>!\n\n"
            "Pretražujte proverene nekretnine širom Srbije, čuvajte omiljene oglase "
            "i dobijajte obaveštenja o promenama cena."
        ),
        "open_app": "Otvori pretragu nekretnina",
        "alerts_on": "Obaveštenja: Uključena",
        "alerts_off": "Obaveštenja: Isključena",
        "lang_switched": "Jezik je promenjen na srpski (latinica).",
        "alerts_toggled_on": "Obaveštenja su uključena.",
        "alerts_toggled_off": "Obaveštenja su isključena.",
        "help": (
            "Dostupne komande:\n"
            "/start — Pokreni aplikaciju\n"
            "/lang — Promeni jezik (SR / RU)\n"
            "/alerts — Uključi/isključi obaveštenja\n"
            "/help — Pomoć"
        ),
    },
    "ru": {
        "welcome": (
            "Добро пожаловать в <b>Serbian Property Hub</b>!\n\n"
            "Ищите недвижимость по всей Сербии на русском и сербском языках, "
            "сохраняйте объекты в избранное и получайте уведомления о новых "
            "объявлениях и снижении цен."
        ),
        "open_app": "Открыть поиск недвижимости",
        "alerts_on": "Уведомления: Включены",
        "alerts_off": "Уведомления: Выключены",
        "lang_switched": "Язык переключён на русский.",
        "alerts_toggled_on": "Уведомления включены.",
        "alerts_toggled_off": "Уведомления выключены.",
        "help": (
            "Доступные команды:\n"
            "/start — Запустить приложение\n"
            "/lang — Переключить язык (SR / RU)\n"
            "/alerts — Включить/выключить уведомления\n"
            "/help — Помощь"
        ),
    },
}


def msg(lang: str, key: str) -> str:
    locale = lang if lang in BOT_MESSAGES else "sr"
    return BOT_MESSAGES[locale][key]
