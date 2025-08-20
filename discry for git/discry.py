import discord
from discord.ext import commands
import logging
import os
import time
import subprocess
import asyncio
from subprocess import Popen
import sys
import pyaudio
import wave
import ffmpeg
from pydub import AudioSegment
import keyboard
import pygame
from pygame import mixer

#вход
with open('tkn.txt', 'r') as file:
    token = file.read()
if not token:
    print('вставьте свой токен на первой строчке текстового файла и перезапустите бота')
    os.system('tkn.txt')

#переменные ыыыыы
prefix = "!"
help = '!v - отправка голосовых сообщений (!v [длительность] [громкость] [индекс аудио девайса]) (узнать индекс можно прописав комманду !di, по умолчанию стоит на 1), !ping - показывает пинг, !botc - отрубает бота, !call - почти закрывает дискорд и отрубает бота, !spam - отправляет определённое сообщение несколько раз (!spam [количество] [сообщение-я], !f - отправляет ваш файл (!f [файл]). приятного использования!😊'
client = discord.Client()
CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 2
RATE = 44100
WAVE_OUTPUT_FILENAME = "rec.wav"
p = pyaudio.PyAudio()
audio_path = "zvon-hrustalya.mp3"
audio_path1 = "zvon-udara-noja-ob-noj.mp3"
audio_path2 = "zvon-udara-noja-ob-noj.mp3"


handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
bot = commands.Bot(command_prefix=prefix, self_bot=True)
print(help)

#гс
@bot.command()
async def v(ctx, duration: int = 5, ad: int = 2, dind: int = 1):
    await ctx.message.edit(content=f'recording... {duration} seconds (loud {ad})')
    device_index = dind
    stream = None
    try:
        stream = p.open(format=FORMAT,
                        channels=CHANNELS,
                        rate=RATE,
                        input=True,
                        input_device_index=device_index,
                        frames_per_buffer=CHUNK)
        frames = []
        for i in range(0, int(RATE / CHUNK * duration)):
            data = stream.read(CHUNK)
            frames.append(data)
    except Exception as e:
        print(f"Отвал: {e}")
    finally:
        if stream is not None:
            stream.stop_stream()
            stream.close()
        p.terminate()
    wf = wave.open(WAVE_OUTPUT_FILENAME, 'wb')
    wf.setnchannels(CHANNELS)
    wf.setsampwidth(p.get_sample_size(FORMAT))
    wf.setframerate(RATE)
    wf.writeframes(b''.join(frames))
    wf.close()
    audio = AudioSegment.from_wav("rec.wav")
    audio = audio.set_frame_rate(44100)
    audio.export("rec.mp3", format="mp3")
    audio = AudioSegment.from_file("rec.mp3", format="mp3")
    louder_audio = audio + ad
    louder_audio.export("output.mp3", format="mp3")
    await ctx.send(file=discord.File('output.mp3'))
    os.remove("rec.wav")
    os.remove("rec.mp3")
    os.system('at.py')
    sys.exit()

#командэ
@bot.command()
async def ping(ctx):
      ping_start_time = time.time()
      await ctx.message.edit(content="wait...")
      ping_end_time = time.time()
      ping_time = round((ping_end_time - ping_start_time) * 1000)
      ping3 = f"pong! {ping_time}ms"
      await ctx.message.edit(content=ping3)

@bot.command()
async def call(ctx):
    await ctx.message.edit(content='Turning off...')
    await asyncio.sleep(0.5)
    try:
        process = Popen(['taskkill', '/F', '/IM', 'Discord.exe'])
        process.wait()
    except Exception as e:
        print(f"херня какая-то: {e}")
    sys.exit()

@bot.command()
async def botc(ctx):
    await ctx.message.edit(content='turning off...')
    pygame.init()
    mixer.init()
    mixer.music.load(audio_path2)
    mixer.music.play()
    await asyncio.sleep(0.5)
    sys.exit()

@bot.command()
async def spam(ctx, numb: int = 3, *, cont: str = ':('):
    await ctx.message.edit(content=f"{cont}")
    for i in range(numb - 1):
        await ctx.send(cont)

@bot.command()
async def f(ctx, *, ph: str):
    try:
        await ctx.send(file=discord.File(ph))
    except FileNotFoundError:
        await ctx.send('file not found')

#проблемэ
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        await ctx.message.edit(content='unknown command')
    else:
        print(f"Поебень: {error}")
        await ctx.send("инвалид синтакс")

@bot.event
async def on_disconnect():
    print("гадство вырубилось по какой-то неведомой херне:(")

@bot.command()
async def di(ctx):
    for i in range(p.get_device_count()):
        print(p.get_device_info_by_index(i))

#штуки прикольные
@bot.event
async def on_ready():
    pygame.init()
    mixer.init()
    mixer.music.load(audio_path)
    mixer.music.play()

@bot.event
async def on_disconnect():
    pygame.init()
    mixer.init()
    mixer.music.load(audio_path1)
    mixer.music.play()

bot.run(token)