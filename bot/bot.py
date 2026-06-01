import os
import json
from datetime import datetime

BOTS_FILE = "./bot/bots.json"

class Bot:
    def __init__(self, name, description, accentColor, logoDataURL):
        self.botsFile = BOTS_FILE
        self.id = f"bot_{str(datetime.now().timestamp()).replace('.','')}"
        self.name = name
        self.description = description
        self.accentColor = accentColor
        self.logoDataURL = logoDataURL
        self.totalQueries = 0
        self.status = "inactive"

    def from_json(data):
        bot = Bot(
            name=data["name"],
            description=data["description"],
            accentColor=data["accentColor"],
            logoDataURL=data["logoDataURL"]
        )
        bot.id = f"bot_{str(datetime.now().timestamp()).replace('.','')}"
        bot.totalQueries = data.get("totalQueries", 0)
        bot.status = data.get("status", "inactive")
        return bot

    def modify(self, name=None, description=None, accentColor=None, logoDataURL=None):
        if name:
            self.name = name
        if description:
            self.description = description
        if accentColor:
            self.accentColor = accentColor
        if logoDataURL:
            self.logoDataURL = logoDataURL
        self.save()

    def delete(self):
        with open(self.botsFile, "r") as f:
            bots = json.load(f)
        bots = [bot for bot in bots if bot["id"] != self.id]
        with open(self.botsFile, "w") as f:
            json.dump(bots, f, indent=4)

    def add_bot(self):
        bot_data = {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "accentColor": self.accentColor,
            "logoDataURL": self.logoDataURL,
            "totalQueries": self.totalQueries,
            "status": self.status
        }
        
        existing = []
        with open(self.botsFile, "r") as f:
            existing = json.load(f)  # Load existing bots
        
        with open(self.botsFile, "w") as f:
            existing.append(bot_data)
            json.dump(existing, f, indent=4)
            
    def save(self):
        with open(self.botsFile, "r") as f:
            bots = json.load(f)
        for i, bot in enumerate(bots):
            if bot["id"] == self.id:
                bots[i] = {
                    "id": self.id,
                    "name": self.name,
                    "description": self.description,
                    "accentColor": self.accentColor,
                    "logoDataURL": self.logoDataURL,
                    "totalQueries": self.totalQueries,
                    "status": self.status
                }
                break
        with open(self.botsFile, "w") as f:
            json.dump(bots, f, indent=4)
            
    def load_all():
        with open(BOTS_FILE, "r") as f:
            return json.load(f)
        
    def load(bot_id):
        with open(BOTS_FILE, "r") as f:
            bots = json.load(f)
        for bot in bots:
            if bot["id"] == bot_id:
                return bot
        return None
    
    def load_bot_object(bot_id):
        bot_data = Bot.load(bot_id)
        if bot_data:
            bot = Bot(
                name=bot_data["name"],
                description=bot_data["description"],
                accentColor=bot_data["accentColor"],
                logoDataURL=bot_data["logoDataURL"]
            )
            bot.id = bot_data["id"]
            bot.totalQueries = bot_data.get("totalQueries", 0)
            bot.status = bot_data.get("status", "inactive")
            return bot
        return None
        
    def activate(self):
        self.status = "active"
        self.save()
        
    def increment_queries(self):
        if self.status == "active":
            self.totalQueries += 1
            self.save()
            return True
        return False
    
    
if __name__ == "__main__":        
    # Create a sample bot
    sample_bot = Bot(
        name="Sample Bot",
        description="This is a sample bot.",
        accentColor="#FF5733",
        logoDataURL="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAUA",
    )
    sample_bot.add_bot()
    
    # Load all bots    
    bots = Bot.load_all()
    print(bots)
    
    # Activate the sample bot and increment queries
    sample_bot.activate()
    for _ in range(5):
        sample_bot.increment_queries()
    print(f"Total Queries for {sample_bot.name}: {sample_bot.totalQueries}")
    
    # Delete the sample bot
    #sample_bot.delete()