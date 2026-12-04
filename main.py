#1
import os
from dotenv import load_dotenv
load_dotenv()
TELEGRAM_API_KEY=os.getenv("TELEGRAM_API_KEY")
# print(TELEGRAM_API_KEY)

from aiogram import Router, F, Dispatcher
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import CommandStart

bot=Bot(token=TELEGRAM_API_KEY)
dp=Dispatcher()
router = Router()

kb = [
    [KeyboardButton(text="Привет"), KeyboardButton(text="Помощь")],
    [KeyboardButton(text="О боте")]
]
reply_markup = ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer("Выберите опцию:", reply_markup=reply_markup)

@router.message(F.text == "Привет")
async def say_hello(message: Message):
    await message.answer("Привет! Я бот-помощник.")

@router.message(F.text == "Помощь")
async def help_info(message: Message):
    await message.answer("Я умею показывать время, дату и считать примеры.")

@router.message(F.text == "О боте")
async def about_bot(message: Message):
    await message.answer("Бот создан Александрой на Python + Aiogram.")

#2
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from datetime import datetime
import os
from dotenv import load_dotenv
load_dotenv()
TELEGRAM_API_KEY=os.getenv("TELEGRAM_API_KEY")
# print(TELEGRAM_API_KEY)

inline_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Время", callback_data="get_time"),
     InlineKeyboardButton(text="Дата", callback_data="get_date")]
])


@router.message(F.text == "/menu")
async def show_menu(message: Message):
    await message.answer("Меню:", reply_markup=inline_kb)


@router.callback_query(F.data.startswith("get_"))
async def process_callback(callback: CallbackQuery):
    if callback.data == "get_time":
        text = f"Сейчас: {datetime.now().strftime('%H:%M:%S')}"
    elif callback.data == "get_date":
        text = f"Сегодня: {datetime.now().strftime('%d.%m.%Y')}"


    await callback.answer(text, show_alert=False)

    await callback.message.edit_text(text)

#3
from aiogram.types import ReplyKeyboardRemove


kb_with_close = [
    [KeyboardButton(text="Привет"), KeyboardButton(text="Помощь")],
    [KeyboardButton(text="О боте"), KeyboardButton(text="Закрыть меню")]
]
main_reply_markup = ReplyKeyboardMarkup(keyboard=kb_with_close, resize_keyboard=True)


@router.message(CommandStart())
async def cmd_start_with_close(message: Message):
    await message.answer("Меню открыто. Нажми 'Закрыть меню', чтобы убрать его.", reply_markup=main_reply_markup)

@router.message(F.text == "Закрыть меню")
async def close_menu(message: Message):
    await message.answer("Клавиатура скрыта.", reply_markup=ReplyKeyboardRemove())

#4

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

user_calculations = {}

def get_calc_keyboard():
    buttons = [
        [InlineKeyboardButton(text=str(i), callback_data=f"num_{i}") for i in range(1, 4)],
        [InlineKeyboardButton(text=str(i), callback_data=f"num_{i}") for i in range(4, 7)],
        [InlineKeyboardButton(text=str(i), callback_data=f"num_{i}") for i in range(7, 10)],
        [InlineKeyboardButton(text="0", callback_data="num_0"),
         InlineKeyboardButton(text=".", callback_data="num_dot")],
        [InlineKeyboardButton(text="+", callback_data="op_add"), InlineKeyboardButton(text="-", callback_data="op_sub"),
         InlineKeyboardButton(text="*", callback_data="op_mul"),
         InlineKeyboardButton(text="/", callback_data="op_div")],
        [InlineKeyboardButton(text="=", callback_data="calc_equal"),
         InlineKeyboardButton(text="C", callback_data="calc_clear")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


@router.message(F.text == "/calc")
async def start_calc(message: Message):
    user_calculations[message.from_user.id] = ""
    await message.answer("Калькулятор:", reply_markup=get_calc_keyboard())


@router.callback_query(F.data.startswith(("num_", "op_")))
async def calc_input(callback: CallbackQuery):
    user_id = callback.from_user.id
    current_expr = user_calculations.get(user_id, "")

    action = callback.data.split("_")[1]

    if action.isdigit() or action == "dot":
        symbol = "." if action == "dot" else action
        new_expr = current_expr + symbol
    else:
        symbols_map = {"add": "+", "sub": "-", "mul": "*", "div": "/"}
        new_expr = current_expr + symbols_map[action]

    user_calculations[user_id] = new_expr
    await callback.message.edit_text(new_expr or "0", reply_markup=get_calc_keyboard())
    await callback.answer()


@router.callback_query(F.data == "calc_equal")
async def calc_result(callback: CallbackQuery):
    user_id = callback.from_user.id
    expr = user_calculations.get(user_id, "")

    try:
        result = eval(expr)
        text = f"{expr} = {result}"
        user_calculations[user_id] = str(result)  # Результат становится новым началом
    except Exception:
        text = "Ошибка вычисления"

    await callback.message.edit_text(text, reply_markup=get_calc_keyboard())
    await callback.answer()


@router.callback_query(F.data == "calc_clear")
async def calc_clear(callback: CallbackQuery):
    user_id = callback.from_user.id
    user_calculations[user_id] = ""
    await callback.message.edit_text("0", reply_markup=get_calc_keyboard())
    await callback.answer()