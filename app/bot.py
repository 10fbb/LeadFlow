from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import KeyboardButton, Message, ReplyKeyboardMarkup, ReplyKeyboardRemove

from .config import get_settings
from .database import Database
from .repository import LeadRepository
from .schemas import LeadCreate


router = Router()


class LeadForm(StatesGroup):
    name = State()
    phone = State()
    service = State()
    comment = State()


@router.message(CommandStart())
async def start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "Здравствуйте! Я помогу оставить заявку. Как к вам обращаться?",
        reply_markup=ReplyKeyboardRemove(),
    )
    await state.set_state(LeadForm.name)


@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Заявка отменена. Для новой заявки отправьте /start.")


@router.message(LeadForm.name, F.text)
async def collect_name(message: Message, state: FSMContext) -> None:
    await state.update_data(name=message.text.strip())
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Отправить номер", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    await message.answer("Укажите телефон или отправьте контакт.", reply_markup=keyboard)
    await state.set_state(LeadForm.phone)


@router.message(LeadForm.phone, F.contact)
async def collect_contact(message: Message, state: FSMContext) -> None:
    await _save_phone_and_continue(message, state, message.contact.phone_number)


@router.message(LeadForm.phone, F.text)
async def collect_phone(message: Message, state: FSMContext) -> None:
    await _save_phone_and_continue(message, state, message.text)


async def _save_phone_and_continue(
    message: Message, state: FSMContext, phone: str
) -> None:
    await state.update_data(phone=phone.strip())
    await message.answer(
        "Какая услуга вас интересует?",
        reply_markup=ReplyKeyboardRemove(),
    )
    await state.set_state(LeadForm.service)


@router.message(LeadForm.service, F.text)
async def collect_service(message: Message, state: FSMContext) -> None:
    await state.update_data(service=message.text.strip())
    await message.answer("Добавьте комментарий или отправьте «-», чтобы пропустить.")
    await state.set_state(LeadForm.comment)


@router.message(LeadForm.comment, F.text)
async def finish(message: Message, state: FSMContext, bot: Bot) -> None:
    settings = get_settings()
    data = await state.get_data()
    comment = "" if message.text.strip() == "-" else message.text.strip()
    database = Database(settings.database_path)
    database.initialize()
    lead = LeadRepository(database).create(
        LeadCreate(
            name=data["name"],
            phone=data["phone"],
            service=data["service"],
            comment=comment,
            source="telegram",
            telegram_user_id=message.from_user.id if message.from_user else None,
        )
    )
    await state.clear()
    await message.answer(
        f"Спасибо! Заявка №{lead.id} сохранена. Менеджер свяжется с вами.",
        reply_markup=ReplyKeyboardRemove(),
    )
    if settings.manager_chat_id:
        await bot.send_message(
            settings.manager_chat_id,
            "\n".join(
                [
                    f"Новая заявка №{lead.id}",
                    f"Имя: {lead.name}",
                    f"Телефон: {lead.phone}",
                    f"Услуга: {lead.service}",
                    f"Комментарий: {lead.comment or '—'}",
                ]
            ),
        )


async def main() -> None:
    settings = get_settings()
    if not settings.telegram_bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not configured")
    logging.basicConfig(level=logging.INFO)
    bot = Bot(settings.telegram_bot_token)
    dispatcher = Dispatcher()
    dispatcher.include_router(router)
    await dispatcher.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

