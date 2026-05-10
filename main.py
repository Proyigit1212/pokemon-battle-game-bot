import discord
import random
from discord.ext import commands
from config import token
from logic import Pokemon


# Bot için yetkileri/intents ayarlama
intents = discord.Intents.default()  # Varsayılan ayarların alınması
intents.messages = True              # Botun mesajları işlemesine izin verme
intents.message_content = True       # Botun mesaj içeriğini okumasına izin verme
intents.guilds = True                # Botun sunucularla çalışmasına izin verme

# Tanımlanmış bir komut önekine ve etkinleştirilmiş amaçlara sahip bir bot oluşturma
bot = commands.Bot(command_prefix='!', intents=intents)

# Bot çalışmaya hazır olduğunda tetiklenen bir olay
@bot.event
async def on_ready():
    print(f'Giriş yapıldı:  {bot.user.name}')  # Botun adını konsola çıktı olarak verir

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("Bu komut için gerekli argümanlar eksik. Kullanım: `!change_stats <stat_name> <new_value>`")
    else:
        await ctx.send(f"Bir hata oluştu: {error}")

# '!go' komutu
@bot.command()
async def go(ctx):
    author = ctx.author.name  # Mesaj yazarının adını alma
    # Kullanıcının zaten bir Pokémon'u olup olmadığını kontrol edin. Eğer yoksa, o zaman...
    if author not in Pokemon.pokemons.keys():
        pokemon = Pokemon(author)  # Yeni bir Pokémon oluşturma
        await pokemon.load_real_stats()  # Gerçek istatistikleri yükle
        await ctx.send(await pokemon.info())  # Pokémon hakkında bilgi gönderilmesi
        image_url = await pokemon.show_img()  # Pokémon resminin URL'sini alma
        if image_url:
            embed = discord.Embed()  # Gömülü mesajı oluşturma
            embed.set_image(url=image_url)  # Pokémon'un görüntüsünün ayarlanması
            await ctx.send(embed=embed)  # Görüntü içeren gömülü bir mesaj gönderme
        else:
            await ctx.send("Pokémonun görüntüsü yüklenemedi!")
    else:
        await ctx.send("Zaten kendi Pokémonunuzu oluşturdunuz!")  # Bir Pokémon'un daha önce oluşturulup oluşturulmadığını gösteren bir mesaj

@bot.command()
async def show(ctx):
    author = ctx.author.name
    if author in Pokemon.pokemons.keys():
        pokemon = Pokemon.pokemons[author]
        await ctx.send(await pokemon.info())
        image_url = await pokemon.show_img()
        stats = await pokemon.get_stats()
        await ctx.send(stats)
        stats_embed = discord.Embed(title="Pokemon istatistikleri", description=stats)
        if image_url:
            embed = discord.Embed()
            embed.set_image(url=image_url)
            await ctx.send(embed=embed)
        else:
            await ctx.send("Pokémonun görüntüsü yüklenemedi!")
    else:
        await ctx.send("Henüz kendi Pokemonunuzu oluşturmadınız! '!go' komutunu kullanarak bir tane oluşturun.")
@bot.command()
async def level_up(ctx):
    author = ctx.author.name
    if author in Pokemon.pokemons.keys():
        pokemon = Pokemon.pokemons[author]
        result = await pokemon.level_up()
        await ctx.send(result)
    else:
        await ctx.send("Henüz kendi Pokemonunuzu oluşturmadınız! '!go' komutunu kullanarak bir tane oluşturun." )
@bot.command()
async def rarity(ctx):
    author = ctx.author.name
    if author in Pokemon.pokemons.keys():
        pokemon = Pokemon.pokemons[author]
        result = await pokemon.rarity()
        await ctx.send(result)
    else:
        await ctx.send("Henüz kendi Pokemonunuzu oluşturmadınız! '!go' komutunu kullanarak bir tane oluşturun." )
@bot.command()
async def go_again(ctx):
    author = ctx.author.name
    pokemon = Pokemon(author)
    await pokemon.load_real_stats()  # Gerçek istatistikleri yükle
    await ctx.send(await pokemon.info())
    image_url = await pokemon.show_img()
    if image_url:
        embed = discord.Embed()
        embed.set_image(url=image_url)
        await ctx.send(embed=embed)
    else:
        await ctx.send("Pokémonun görüntüsü yüklenemedi!")
@bot.command()
async def inventory(ctx):
    author = ctx.author.name
    if author in Pokemon.pokemons.keys():
        pokemon = Pokemon.pokemons[author]
        result = await pokemon.inventory()
        await ctx.send(result)
    else:
        await ctx.send("Henüz kendi Pokemonunuzu oluşturmadınız! '!go' komutunu kullanarak bir tane oluşturun." )
@bot.command()
async def attack(ctx):
    author = ctx.author.name
    if author in Pokemon.pokemons.keys():
        pokemon = Pokemon.pokemons[author]
        result = await pokemon.attack()
        await ctx.send(result)
    else:
        await ctx.send("Henüz kendi Pokemonunuzu oluşturmadınız! '!go' komutunu kullanarak bir tane oluşturun." )


@bot.command()
async def savaş_başlat(ctx):
    author = ctx.author.name
    opponent_name = ctx.message.mentions[0].name if ctx.message.mentions else None
    
    if not opponent_name:
        await ctx.send("Lütfen savaşmak istediğiniz oyuncuyu etiketleyin: `!savaş_başlat @oyuncu`")
        return
    
    if author not in Pokemon.pokemons.keys():
        await ctx.send(f"@{author}, henüz Pokémonunuz yok! '!go' komutunu kullanarak bir tane oluşturun.")
        return
    
    if opponent_name not in Pokemon.pokemons.keys():
        await ctx.send(f"@{opponent_name}, henüz Pokémonu yok!")
        return
    
    # Zaten aktif bir savaş var mı kontrol et
    battle = Pokemon.get_battle_status(author, opponent_name)
    if battle:
        await ctx.send(f"@{author} ve @{opponent_name} zaten bir savaşta! Savaş devam ediyor.")
        return
    
    pokemon1 = Pokemon.pokemons[author]
    pokemon2 = Pokemon.pokemons[opponent_name]
    
    message = await pokemon1.start_battle(pokemon2)
    await ctx.send(message)
@bot.command()
async def pokemon_sec(ctx):
    author = ctx.author.name
    if author in Pokemon.pokemons.keys():
        pokemon = Pokemon.pokemons[author]
        result = await pokemon.pokemon_sec()
        await ctx.send(result)
    else:
        await ctx.send("Henüz kendi Pokemonunuzu oluşturmadınız! '!go' komutunu kullanarak bir tane oluşturun." )
@bot.command()
async def saldır(ctx):
    author = ctx.author.name
    opponent_name = ctx.message.mentions[0].name if ctx.message.mentions else None
    
    if not opponent_name:
        await ctx.send("Lütfen kimi saldıracağınızı belirtin: `!saldır @oyuncu`")
        return
    
    # Aktif savaş var mı kontrol et
    battle = Pokemon.get_battle_status(author, opponent_name)
    if not battle:
        await ctx.send(f"@{author} ve @{opponent_name} arasında aktif bir savaş yok! Önce `!savaş_başlat @oyuncu` kullanın.")
        return
    
    # Sırasıyla oyna
    if battle["current_turn"] != author:
        await ctx.send(f"Şu anda sıra @{battle['current_turn']}'de! Lütfen bekleyin.")
        return
    
    attacker = Pokemon.pokemons[author]
    defender = Pokemon.pokemons[opponent_name]
    
    # Saldırı turunu yürüt
    status, message = await attacker.battle_round(attacker, defender)
    await ctx.send(message)
    
    # Savaş bitti mi?
    if status == "end":
        Pokemon.end_battle(author, opponent_name)
    else:
        # Sırayı değiştir ve seçim bekleme durumunu sıfırla
        battle["current_turn"] = opponent_name
        battle["waiting_for_choice"] = True
        battle["round"] += 1
        
        # Rakibe seçenekleri göster
        opponent_pokemon = Pokemon.pokemons[opponent_name]
        enemy_name = opponent_pokemon.name if opponent_pokemon.name else "Pokémon"
        
        choice_message = f"\n➡️ Sırada: @{opponent_name}\n"
        choice_message += f"Ne yapmak istiyorsunuz?\n"
        choice_message += f"💥 Saldırmak için: `!saldır @{author}`\n"
        choice_message += f"❤️ Can yenilemek için: `!iyileş @{author}`"
        
        await ctx.send(choice_message)

@bot.command()
async def iyileş(ctx):
    author = ctx.author.name
    opponent_name = ctx.message.mentions[0].name if ctx.message.mentions else None
    
    if not opponent_name:
        await ctx.send("Lütfen kimi iyileşirken hedefleyeceğinizi belirtin: `!iyileş @oyuncu`")
        return
    
    # Aktif savaş var mı kontrol et
    battle = Pokemon.get_battle_status(author, opponent_name)
    if not battle:
        await ctx.send(f"@{author} ve @{opponent_name} arasında aktif bir savaş yok! Önce `!savaş_başlat @oyuncu` kullanın.")
        return
    
    # Sırasıyla oyna
    if battle["current_turn"] != author:
        await ctx.send(f"Şu anda sıra @{battle['current_turn']}'de! Lütfen bekleyin.")
        return
    
    pokemon = Pokemon.pokemons[author]
    
    # İyileşme turunu yürüt
    message = await pokemon.heal()
    await ctx.send(message)
    
    # Sırayı değiştir ve seçim bekleme durumunu sıfırla
    battle["current_turn"] = opponent_name
    battle["waiting_for_choice"] = True
    battle["round"] += 1
    
    # Rakibe seçenekleri göster
    opponent_pokemon = Pokemon.pokemons[opponent_name]
    enemy_name = opponent_pokemon.name if opponent_pokemon.name else "Pokémon"
    
    choice_message = f"\n➡️ Sırada: @{opponent_name}\n"
    choice_message += f"Ne yapmak istiyorsunuz?\n"
    choice_message += f"💥 Saldırmak için: `!saldır @{author}`\n"
    choice_message += f"❤️ Can yenilemek için: `!iyileş @{author}`"
    
    await ctx.send(choice_message)
@bot.command()
async def savaş_dur(ctx):
    author = ctx.author.name
    opponent_name = ctx.message.mentions[0].name if ctx.message.mentions else None
    
    if not opponent_name:
        await ctx.send("Lütfen hangi savaşı durduracağınızı belirtin: `!savaş_dur @oyuncu`")
        return
    
    if Pokemon.end_battle(author, opponent_name):
        await ctx.send(f"@{author} ve @{opponent_name} arasındaki savaş sonlandırıldı.")
    else:
        await ctx.send(f"@{author} ve @{opponent_name} arasında aktif bir savaş yok!")
@bot.command()
async def feed(ctx):
    author = ctx.author.name
    if author in Pokemon.pokemons.keys():
        pokemon = Pokemon.pokemons[author]
        result = await pokemon.feed()
        await ctx.send(result)
    else:
        await ctx.send("Henüz kendi Pokemonunuzu oluşturmadınız! '!go' komutunu kullanarak bir tane oluşturun." )
@bot.command()
async def type(ctx):
    author = ctx.author.name
    if author in Pokemon.pokemons.keys():
        pokemon = Pokemon.pokemons[author]
        result = await pokemon.type()
        await ctx.send(result)
    else:
        await ctx.send("Henüz kendi Pokemonunuzu oluşturmadınız! '!go' komutunu kullanarak bir tane oluşturun." )

bot.run(token)