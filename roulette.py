import discord
from discord.ext import commands
import random
import datetime


# Класс для обработки кнопок вызова
class RouletteView(discord.ui.View):
    def __init__(self, challenger: discord.Member, opponent: discord.Member):
        super().__init__(timeout=60.0)
        self.challenger = challenger
        self.opponent = opponent

    @discord.ui.button(label="Принять вызов ⚔️", style=discord.ButtonStyle.danger)
    async def accept(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.opponent:
            await interaction.response.send_message("Этот вызов брошен не вам!", ephemeral=True)
            return

        self.stop()
        await interaction.response.send_message(
            f"🎰 Игра началась! {self.challenger.mention} против {self.opponent.mention}...")

        players = [self.challenger, self.opponent]
        loser = random.choice(players)
        winner = self.challenger if loser == self.opponent else self.opponent

        duration = datetime.timedelta(minutes=15)

        try:
            await loser.timeout(duration, reason="Проиграл в Русскую Рулетку")
            await interaction.channel.send(
                f"💥 **БАХ!** Пуля досталась {loser.mention}. Он отправляется в мут на 15 минут! \n"
                f"🏆 {winner.mention} выживает и побеждает в этой дуэли!"
            )
        except discord.Forbidden:
            await interaction.channel.send(
                f"💥 Бот крутит барабан... Пуля должна была попасть в {loser.mention}, "
                f"но у бота нет прав замутить этого игрока! 🤷‍♂️"
            )

    @discord.ui.button(label="Струсить 🏃‍♂️", style=discord.ButtonStyle.secondary)
    async def decline(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.opponent:
            await interaction.response.send_message("Этот вызов брошен не вам!", ephemeral=True)
            return

        self.stop()
        await interaction.response.send_message(
            f"🐔 {self.opponent.mention} испугался и отклонил вызов {self.challenger.mention}!")

    async def on_timeout(self):
        self.stop()


# Сам Ког (наш модуль игры)
class Roulette(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="рулетка")
    async def roulette(self, ctx, opponent: discord.Member = None):
        # 1. Если игрок ввёл просто /рулетка без упоминания
        if opponent is None:
            await ctx.send(f"❌ {ctx.author.mention}, укажите соперника! Пример: `/рулетка @игрок`")
            return

        if opponent == ctx.author:
            await ctx.send("Вы не можете вызвать самого себя! 😉")
            return

        if opponent.bot:
            await ctx.send("Боты не играют в азартные игры!")
            return

        view = RouletteView(challenger=ctx.author, opponent=opponent)
        await ctx.send(
            f"🔔 {opponent.mention}, игрок {ctx.author.mention} вызывает вас на дуэль в **Русскую Рулетку**! \n"
            f"💀 Проигравший получит **мут на 15 минут**. У вас есть 1 минута, чтобы принять решение.",
            view=view
        )

    # 2. Обработчик на случай, если ввели несуществующего игрока (например: /рулетка привет)
    @roulette.error
    async def roulette_error(self, ctx, error):
        if isinstance(error, commands.MemberNotFound):
            await ctx.send(f"❌ {ctx.author.mention}, я не нашёл такого участника на сервере. Упомяните его через `@`!")


# Функция для подключения кога к боту
async def setup(bot):
    await bot.add_cog(Roulette(bot))
