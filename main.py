import discord
from discord.ext import tasks
import socket
import asyncio
from datetime import datetime
import os

# --------- CONFIGURAÇÃO ---------
CHANNEL_ID = 1443391549772791808
SERVER_IP = "26.122.253.221"
SERVER_PORT = 5000
CHECK_INTERVAL = 5
# --------------------------------

intents = discord.Intents.default()
intents.guilds = True
client = discord.Client(intents=intents)

_last_message = None
_last_status = None


def check_server(ip: str, port: int, timeout: float = 2.0) -> bool:
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((ip, port))
        sock.close()
        return result == 0
    except Exception:
        return False


def create_minimal_embed(online: bool) -> discord.Embed:
    hora = datetime.now().strftime("%H:%M")

    if online:
        title = "🟢 Servidor Online"
        description = "**Survival Squad está disponível!**\nEntre agora e continue sua aventura no mundo survival!"
        footer = f"(Online às {hora})"
        color = 0x32FF8A
    else:
        title = "🔴 Servidor Offline"
        description = "**Survival Squad está indisponível no momento.**"
        footer = f"(Offline às {hora})"
        color = 0xFF4D67

    embed = discord.Embed(title=title, description=description, color=color)
    embed.set_footer(text=footer)
    return embed


async def send_new_status_message(channel: discord.TextChannel, online: bool):
    global _last_message

    if _last_message:
        try:
            await _last_message.delete()
            await asyncio.sleep(1)
        except:
            await asyncio.sleep(0.5)

    embed = create_minimal_embed(online)
    _last_message = await channel.send(embed=embed)


@tasks.loop(seconds=CHECK_INTERVAL)
async def status_check_loop():
    global _last_status

    channel = client.get_channel(CHANNEL_ID)
    if channel is None:
        print("Canal não encontrado.")
        return

    online = check_server(SERVER_IP, SERVER_PORT)

    if _last_status is None or online != _last_status:
        await send_new_status_message(channel, online)

    _last_status = online


@client.event
async def on_ready():
    print(f"Bot iniciado como {client.user}")
    await asyncio.sleep(1)
    if not status_check_loop.is_running():
        status_check_loop.start()


@client.event
async def on_error(event, *args, **kwargs):
    print(f"Erro no evento {event}: ", args, kwargs)


if __name__ == "__main__":
    TOKEN = os.getenv("DISCORD_TOKEN")
    if not TOKEN:
        print("ERRO: Variável DISCORD_TOKEN não encontrada no Railway.")
    else:
        client.run(TOKEN)
