from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    WebAppInfo,
)
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.bot.i18n import msg
from app.core.config import get_settings
from app.db.enums import LanguageCode
from app.db.models.users import User, UserPreference
from app.db.session import AsyncSessionLocal

router = Router()


def _build_main_keyboard(
    lang: str, alerts_enabled: bool, mini_app_url: str
) -> InlineKeyboardMarkup:
    alerts_label = msg(lang, "alerts_on") if alerts_enabled else msg(lang, "alerts_off")
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=msg(lang, "open_app"),
                    web_app=WebAppInfo(url=mini_app_url),
                )
            ],
            [
                InlineKeyboardButton(text="SR (Latinica)", callback_data="set_lang:sr"),
                InlineKeyboardButton(text="RU (Русский)", callback_data="set_lang:ru"),
            ],
            [
                InlineKeyboardButton(text=alerts_label, callback_data="toggle_alerts"),
            ],
        ]
    )


async def _get_or_create_user(
    telegram_id: int,
    username: str | None,
    first_name: str | None,
    last_name: str | None,
    language_code: str | None,
) -> tuple[str, bool]:
    async with AsyncSessionLocal() as session:
        user = (
            await session.execute(
                select(User)
                .where(User.telegram_id == telegram_id)
                .options(selectinload(User.preferences))
            )
        ).scalar_one_or_none()

        if not user:
            default_lang = LanguageCode.RU if language_code == "ru" else LanguageCode.SR
            user = User(
                telegram_id=telegram_id,
                username=username,
                first_name=first_name,
                last_name=last_name,
            )
            session.add(user)
            await session.flush()
            prefs = UserPreference(user_id=user.id, language=default_lang)
            session.add(prefs)
            await session.commit()
            return default_lang.value, True

        lang = user.preferences.language.value if user.preferences else "sr"
        alerts = user.preferences.notifications_enabled if user.preferences else True
        return lang, alerts


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    if not message.from_user:
        return
    settings = get_settings()
    lang, alerts = await _get_or_create_user(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name,
        language_code=message.from_user.language_code,
    )
    await message.answer(
        msg(lang, "welcome"),
        reply_markup=_build_main_keyboard(lang, alerts, settings.mini_app_url),
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    if not message.from_user:
        return
    lang, _ = await _get_or_create_user(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name,
        language_code=message.from_user.language_code,
    )
    await message.answer(msg(lang, "help"))


@router.message(Command("lang"))
async def cmd_lang(message: Message) -> None:
    if not message.from_user:
        return
    settings = get_settings()
    async with AsyncSessionLocal() as session:
        user = (
            await session.execute(
                select(User)
                .where(User.telegram_id == message.from_user.id)
                .options(selectinload(User.preferences))
            )
        ).scalar_one_or_none()
        if user and user.preferences:
            new_lang = (
                LanguageCode.RU if user.preferences.language == LanguageCode.SR else LanguageCode.SR
            )
            user.preferences.language = new_lang
            await session.commit()
            lang = new_lang.value
            alerts = user.preferences.notifications_enabled
        else:
            lang, alerts = "sr", True
    await message.answer(
        msg(lang, "lang_switched"),
        reply_markup=_build_main_keyboard(lang, alerts, settings.mini_app_url),
    )


@router.message(Command("alerts"))
async def cmd_alerts(message: Message) -> None:
    if not message.from_user:
        return
    settings = get_settings()
    async with AsyncSessionLocal() as session:
        user = (
            await session.execute(
                select(User)
                .where(User.telegram_id == message.from_user.id)
                .options(selectinload(User.preferences))
            )
        ).scalar_one_or_none()
        if user and user.preferences:
            user.preferences.notifications_enabled = not user.preferences.notifications_enabled
            await session.commit()
            lang = user.preferences.language.value
            alerts = user.preferences.notifications_enabled
        else:
            lang, alerts = "sr", True
    key = "alerts_toggled_on" if alerts else "alerts_toggled_off"
    await message.answer(
        msg(lang, key),
        reply_markup=_build_main_keyboard(lang, alerts, settings.mini_app_url),
    )


@router.callback_query(F.data.startswith("set_lang:"))
async def cb_set_lang(callback: CallbackQuery) -> None:
    if not callback.from_user or not callback.data:
        return
    target_lang = callback.data.split(":", 1)[1]
    lang_enum = LanguageCode.RU if target_lang == "ru" else LanguageCode.SR
    settings = get_settings()

    async with AsyncSessionLocal() as session:
        user = (
            await session.execute(
                select(User)
                .where(User.telegram_id == callback.from_user.id)
                .options(selectinload(User.preferences))
            )
        ).scalar_one_or_none()
        alerts = True
        if user and user.preferences:
            user.preferences.language = lang_enum
            alerts = user.preferences.notifications_enabled
            await session.commit()

    await callback.answer(msg(lang_enum.value, "lang_switched"))
    if isinstance(callback.message, Message):
        await callback.message.edit_text(
            msg(lang_enum.value, "welcome"),
            reply_markup=_build_main_keyboard(lang_enum.value, alerts, settings.mini_app_url),
        )


@router.callback_query(F.data == "toggle_alerts")
async def cb_toggle_alerts(callback: CallbackQuery) -> None:
    if not callback.from_user:
        return
    settings = get_settings()
    async with AsyncSessionLocal() as session:
        user = (
            await session.execute(
                select(User)
                .where(User.telegram_id == callback.from_user.id)
                .options(selectinload(User.preferences))
            )
        ).scalar_one_or_none()
        lang = "sr"
        alerts = True
        if user and user.preferences:
            user.preferences.notifications_enabled = not user.preferences.notifications_enabled
            alerts = user.preferences.notifications_enabled
            lang = user.preferences.language.value
            await session.commit()

    key = "alerts_toggled_on" if alerts else "alerts_toggled_off"
    await callback.answer(msg(lang, key))
    if isinstance(callback.message, Message):
        await callback.message.edit_reply_markup(
            reply_markup=_build_main_keyboard(lang, alerts, settings.mini_app_url),
        )
