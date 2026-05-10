import aiohttp  # Eşzamansız HTTP istekleri için bir kütüphane
import random

class Pokemon:
    pokemons = {}
    active_battles = {}  # Aktif savaşları takip etmek için
    # Nesne başlatma (kurucu)
    def __init__(self, pokemon_trainer):
        self.pokemon_trainer = pokemon_trainer
        self.pokemon_number = random.randint(1, 1000)
        self.name = None
        self.custom_stats = {}
        self.hp = None  # Pokémon'un sağlık puanı (API'den yüklenecek)
        self.power = None  # Pokémon'un saldırı gücü (API'den yüklenecek)
        if pokemon_trainer not in Pokemon.pokemons:
            Pokemon.pokemons[pokemon_trainer] = self
        else:
            self = Pokemon.pokemons[pokemon_trainer]

    async def load_real_stats(self):
        """Pokémon'un gerçek HP ve Attack istatistiklerini API'den yükle"""
        url = f"https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    stats = data.get("stats", [])
                    for stat in stats:
                        stat_name = stat["stat"]["name"]
                        base_stat = stat["base_stat"]
                        if stat_name == "hp":
                            self.hp = base_stat
                            self.custom_stats["hp"] = base_stat
                        elif stat_name == "attack":
                            self.power = base_stat
                            self.custom_stats["attack"] = base_stat
                else:
                    # API başarısız olursa varsayılan değerler
                    self.hp = 100
                    self.power = 80

    async def get_name(self):
        # PokeAPI aracılığıyla bir pokémonun adını almak için asenktron metot
        url = f'https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}'  # İstek için URL API
        async with aiohttp.ClientSession() as session:  #  HTTP oturumu açma
            async with session.get(url) as response:  # GET isteği gönderme
                if response.status == 200:
                    data = await response.json()  # JSON yanıtının alınması ve çözümlenmesi
                    return data['forms'][0]['name']  #  Pokémon adını döndürme
                else:
                    return "Pikachu"  # İstek başarısız olursa varsayılan adı döndürür

    async def info(self):
        # Pokémon hakkında bilgi döndüren bir metot
        if not self.name:
            self.name = await self.get_name()  # Henüz yüklenmemişse bir adın geri alınması
        return f"Pokémonunuzun ismi: {self.name}"  # Pokémon adını içeren dizeyi döndürür

    async def show_img(self):
        url = f"https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return data["sprites"]["front_default"]
                else:
                    return None

    async def get_stats(self):
        url = f"https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    stats = data.get("stats", [])
                    stats_text = ""
                    for stat in stats:
                        stat_name = stat["stat"]["name"]
                        base_stat = self.custom_stats.get(stat_name, stat["base_stat"])
                        stats_text += f"{stat_name.capitalize()}: {base_stat}\n"
                    return stats_text.strip()
                else:
                    return "İstatistikler alınamadı"

    async def level_up(self):
        # Pokémon'un seviyesini artırmak için bir metot
        url = f"https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    stats = data.get("stats", [])
                    for stat in stats:
                        stat_name = stat["stat"]["name"]
                        base_stat = self.custom_stats.get(stat_name, stat["base_stat"])
                        self.custom_stats[stat_name] = base_stat + 10  # Her istatistiği 10 artırır
                    return "Seviye atlandı! Tüm istatistikler 10 puan artırıldı."
                else:
                    return "İstatistikler alınamadı, seviye atlanamadı."
    async def rarity(self):
        url = f"https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    base_experience = data.get("base_experience", 0)
                    if base_experience < 100:
                        return "Nadirlik: Yaygın"
                    elif base_experience < 200:
                        return "Nadirlik: Nadir"
                    else:
                        return "Nadirlik: Efsanevi"
                else:
                    return "Nadirlik bilgisi alınamadı."
    async def go_again(self):
        self.pokemon_number = random.randint(1, 1000)
        self.name = None
        self.custom_stats = {}
        return 
    async def inventory(self):
        inventory_text = "Envanterinizdeki Pokémonlar:\n"
        for trainer, pokemon in Pokemon.pokemons.items():
            inventory_text += f"{trainer}: {pokemon.name if pokemon.name else 'Adı Yükleniyor...'}\n"
        return inventory_text.strip()
    async def attack(self, enemy):
        if enemy.hp > self.power:
            enemy.hp -= self.power
            return f"Pokémon eğitmeni @{self.pokemon_trainer} @{enemy.pokemon_trainer}'ne saldırdı\n@{enemy.pokemon_trainer}'nin sağlık durumu {enemy.hp}"
        else:
            enemy.hp = 0
            return f"Pokémon eğitmeni @{self.pokemon_trainer} @{enemy.pokemon_trainer}'ni yendi!"
    async def fight_request(self, enemy):
        if enemy.hp <= 0:
            return f"@{enemy.pokemon_trainer}'nin Pokémonu zaten yenilmiş durumda!"
        if self.hp <= 0:
            return f"@{self.pokemon_trainer}'nin Pokémonu zaten yenilmiş durumda!"
        result = await self.attack(enemy)
        return result   
    async def accept_fight(self, enemy):
        if enemy.hp <= 0:
            return f"@{enemy.pokemon_trainer}'nin Pokémonu zaten yenilmiş durumda!"
        if self.hp <= 0:
            return f"@{self.pokemon_trainer}'nin Pokémonu zaten yenilmiş durumda!"
        result = await self.attack(enemy)
        return result
    async def reject_fight(self, enemy):
        return f"@{self.pokemon_trainer} @{enemy.pokemon_trainer}'nin dövüş teklifini reddetti!"
    
    async def heal(self):
        """Pokémon'u iyileştir"""
        if self.hp < 150:  # Maksimum HP'yi 150 olarak kabul edelim
            old_hp = self.hp
            # Rastgele iyileşme miktarı (20-50 arası)
            heal_amount = random.randint(20, 50)
            self.hp += heal_amount
            
            # Maksimum HP'yi aşmasın
            if self.hp > 150:
                self.hp = 150
            
            pokemon_name = self.name if self.name else "Pokémon"
            message = f"❤️ **İyileşme**\n"
            message += f"@{self.pokemon_trainer}'nin {pokemon_name}'ı iyileşti!\n"
            message += f"💚 HP: {old_hp} → {self.hp} (+{heal_amount})\n"
            return message
        else:
            pokemon_name = self.name if self.name else "Pokémon"
            return f"@{self.pokemon_trainer}'nin {pokemon_name}'ı zaten tam sağlıkta!"
    
    async def battle_round(self, attacker, defender):
        """Savaş turunu yönet - attacker'ın defender'a saldırması"""
        if defender.hp <= 0:
            return None, f"@{defender.pokemon_trainer}'nin Pokémonu zaten yenilmiş!"
        
        # Hasar hesapla (power'ın %50-100'ü arasında rastgele)
        damage = random.randint(int(attacker.power * 0.5), attacker.power)
        defender.hp -= damage
        
        # HP'yi 0'ın altına düşmesin diye kontrol et
        if defender.hp < 0:
            defender.hp = 0
        
        # Savaş sonucu mesajı
        attacker_pokemon_name = attacker.name if attacker.name else "Pokémon"
        defender_pokemon_name = defender.name if defender.name else "Pokémon"
        
        round_text = f"⚔️ **Savaş Turu**\n"
        round_text += f"@{attacker.pokemon_trainer}'nin {attacker_pokemon_name}'ı saldırdı!\n"
        round_text += f"💥 Hasar: {damage}\n"
        round_text += f"❤️ @{defender.pokemon_trainer}'nin {defender_pokemon_name}'ının HP'si: {defender.hp}\n"
        
        # Eğer defender'ın HP'si 0 veya daha az ise, savaş bitti
        if defender.hp <= 0:
            round_text += f"\n🏆 @{attacker.pokemon_trainer} kazandı! @{defender.pokemon_trainer}'nin Pokémonu yenildi!"
            return "end", round_text
        
        return "continue", round_text
    
    async def start_battle(self, enemy):
        """Savaşı başlat"""
        battle_key = tuple(sorted([self.pokemon_trainer, enemy.pokemon_trainer]))
        Pokemon.active_battles[battle_key] = {
            "player1": self,
            "player2": enemy,
            "current_turn": self.pokemon_trainer,
            "round": 0,
            "waiting_for_choice": True  # Oyuncu seçimini bekliyor
        }
        
        self_name = self.name if self.name else "Pokémon"
        enemy_name = enemy.name if enemy.name else "Pokémon"
        
        message = f"⚔️ **SAVAŞ BAŞLADI!**\n\n"
        message = f"pokemonunu seçmek için !pokemon_sec komutunu kullanın\n\n"
        message += f"@{self.pokemon_trainer}'nin {self_name} (HP: {self.hp})\n"
        message += f"VS\n"
        message += f"@{enemy.pokemon_trainer}'nin {enemy_name} (HP: {enemy.hp})\n\n"
        message += f"Sırada: @{self.pokemon_trainer}\n"
        message += f"Ne yapmak istiyorsunuz?\n"
        message += f"💥 Saldırmak için: `!saldır @{enemy.pokemon_trainer}`\n"
        message += f"❤️ Can yenilemek için: `!iyileş @{enemy.pokemon_trainer}`"
        
        return message
    
    @staticmethod
    def get_battle_status(player1_trainer, player2_trainer):
        """Aktif savaşı getir"""
        battle_key = tuple(sorted([player1_trainer, player2_trainer]))
        return Pokemon.active_battles.get(battle_key)
    
    @staticmethod
    def end_battle(player1_trainer, player2_trainer):
        """Savaşı bitir"""
        battle_key = tuple(sorted([player1_trainer, player2_trainer]))
        if battle_key in Pokemon.active_battles:
            del Pokemon.active_battles[battle_key]
            return True
        return False

    async def feed(self):
        time_since_last_feed = lambda: random.randint(0, 210)  # Son beslenmeden bu yana geçen süre (0-2 saat arası)
        """Pokémon'u besleyerek güçlendirme"""
        if self.hp < 150:  # Maksimum HP'yi 150 olarak kabul edelim
            old_hp = self.hp
            # Rastgele beslenme miktarı (10-30 arası)
            feed_amount = random.randint(10, 30)
            self.hp += feed_amount
            
            # Maksimum HP'yi aşmasın
            if self.hp > 150:
                self.hp = 150
            if time_since_last_feed() < 360:  # Son beslenmeden bu yana 1 saat geçmediyse
                feed_amount = int(feed_amount * 0.5)  # Beslenme etkisi yarıya düşer
            pokemon_name = self.name if self.name else "Pokémon"
            message = f"🍎 **Beslenme**\n"
            message += f"@{self.pokemon_trainer}'nin {pokemon_name}'ı beslendi!\n"
            message += f"💚 HP: {old_hp} → {self.hp} (+{feed_amount})\n"
            return message
        else:
            pokemon_name = self.name if self.name else "Pokémon"
            return f"@{self.pokemon_trainer}'nin {pokemon_name}'ı zaten tam sağlıkta!"
    async def type(self):
        url = f"https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    types = data.get("types", [])
                    type_names = [t["type"]["name"].capitalize() for t in types]
                    return f"Pokémonunuzun türleri: {', '.join(type_names)}"
                else:
                    return "Tür bilgisi alınamadı."
    async def pokemon_sec(self):
        url = f"https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    self.name = data['forms'][0]['name'].capitalize()
                    return f"Pokémonunuzun adı '{self.name}' olarak belirlendi!"
                else:
                    return "Pokémon adı alınamadı, lütfen tekrar deneyin."
class bot_player:
    def __init__(self, pokemon_trainer):
        self.pokemon_trainer = pokemon_trainer
        self.pokemon_number = random.randint(1, 1000)
        self.name = None
        self.custom_stats = {}
        self.hp = None
        self.power = None
    async def load_real_stats(self):
        url = f"https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    stats = data.get("stats", [])
                    for stat in stats:
                        stat_name = stat["stat"]["name"]
                        base_stat = stat["base_stat"]
                        if stat_name == "hp":
                            self.hp = base_stat
                            self.custom_stats["hp"] = base_stat
                        elif stat_name == "attack":
                            self.power = base_stat
                            self.custom_stats["attack"] = base_stat
                else:
                    self.hp = 100
                    self.power = 80
    async def get_name(self):
        url = f'https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return data['forms'][0]['name']
                else:
                    return "Pikachu"
    async def info(self):
        if not self.name:
            self.name = await self.get_name()
        return f"Pokémonunuzun ismi: {self.name}"
    async def show_img(self):
        url = f"https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return data["sprites"]["front_default"]
                else:
                    return None
    async def get_stats(self):
        url = f"https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    stats = data.get("stats", [])
                    stats_text = ""
                    for stat in stats:
                        stat_name = stat["stat"]["name"]
                        base_stat = self.custom_stats.get(stat_name, stat["base_stat"])
                        stats_text += f"{stat_name.capitalize()}: {base_stat}\n"
                    return stats_text.strip()
                else:
                    return "İstatistikler alınamadı"
    async def level_up(self):
        url = f"https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    stats = data.get("stats", [])
                    for stat in stats:
                        stat_name = stat["stat"]["name"]
                        base_stat = self.custom_stats.get(stat_name, stat["base_stat"])
                        self.custom_stats[stat_name] = base_stat + 10
                    return "Seviye atlandı! Tüm istatistikler 10 puan artırıldı."
                else:
                    return "İstatistikler alınamadı, seviye atlanamadı."
    async def rarity(self):
        url = f"https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    base_experience = data.get("base_experience", 0)
                    if base_experience < 100:
                        return "Nadirlik: Yaygın"
                    elif base_experience < 200:
                        return "Nadirlik: Nadir"
                    else:
                        return "Nadirlik: Efsanevi"
                else:
                    return "Nadirlik bilgisi alınamadı."
    async def type(self):
        url = f"https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    types = data.get("types", [])
                    type_names = [t["type"]["name"].capitalize() for t in types]
                    return f"Pokémonunuzun türleri: {', '.join(type_names)}"
                else:
                    return "Tür bilgisi alınamadı."
    async def pokemon_sec(self):
        url = f"https://pokeapi.co/api/v2/pokemon/{self.pokemon_number}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    self.name = data['forms'][0]['name'].capitalize()
                    return f"Pokémonunuzun adı '{self.name}' olarak belirlendi!"
                else:
                    return "Pokémon adı alınamadı, lütfen tekrar deneyin."
    async def attack(self, enemy):
        if enemy.hp > self.power:
            enemy.hp -= self.power
            return f"Pokémon eğitmeni @{self.pokemon_trainer} @{enemy.pokemon_trainer}'ne saldırdı\n@{enemy.pokemon_trainer}'nin sağlık durumu {enemy.hp}"
        else:
            enemy.hp = 0
            return f"Pokémon eğitmeni @{self.pokemon_trainer} @{enemy.pokemon_trainer}'ni yendi!"
        
    
        
        
        



        