import discord
from discord.ext import commands
import random


class Casic(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="dice")
    async def dice(self, ctx, bet: int = None, number: int = None):
        user_id = ctx.author.id

        # 🟢 БЕЗОПАСНО: Берём базу данных прямо из объекта bot
        db = getattr(self.bot, 'db', None)
        if db is None:
            await ctx.send("❌ КРИТИЧЕСКАЯ ОШИБКА: База данных не привязана к `bot.db` в файле main10.py!")
            return

        # Получаем баланс из БД
        balance = await db.get_balance(user_id)

        if bet is None:
            await ctx.send(f"❌ {ctx.author.mention}, укажите ставку! Пример: `/dice 100 4`")
            return
        if bet <= 0:
            await ctx.send(f"❌ {ctx.author.mention}, ставка должна быть больше 0!")
            return
        if number is None or number < 1 or number > 6:
            await ctx.send(f"❌ {ctx.author.mention}, выберите число на кубике от 1 до 6! Пример: `/dice {bet} 4`")
            return
        if bet > balance:
            await ctx.send(f"❌ {ctx.author.mention}, у вас недостаточно средств! Баланс: **{balance}**")
            return

        bot_roll = random.randint(1, 6)

        if number == bot_roll:
            win_amount = bet * 5  # Выигрыш x5
            await db.update_balance(user_id, win_amount)

            embed = discord.Embed(
                title="🎲 Кубик: ПОБЕДА! 🎲",
                description=f"Выпало число **{bot_roll}**! Вы угадали!",
                color=discord.Color.green()
            )
            embed.add_field(name="Ваш выигрыш:", value=f"+**{win_amount}** 🪙")
        else:
            un_bet = bet * -1
            await db.update_balance(user_id, un_bet)

            embed = discord.Embed(
                title="🎲 Кубик: ПРОИГРЫШ 🎲",
                description=f"Выпало число **{bot_roll}**, а вы загадали **{number}**.",
                color=discord.Color.red()
            )
            embed.add_field(name="Потери:", value=f"-**{bet}** 🪙")

        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Casic(bot))
