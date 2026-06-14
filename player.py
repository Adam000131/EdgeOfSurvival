class Player:
    def __init__(self):
        self.health = 100
        self.energy = 80
        self.hunger = 20
        self.morale = 70

        self.inventory = {
            "Flashlight": 1,
            "Bandages": 2,
            "Food Rations": 2,
            "Emergency Radio": 1
        }

    def update_stats(self, health=0, energy=0, hunger=0, morale=0):
        self.health += health
        self.energy += energy
        self.hunger += hunger
        self.morale += morale

        self.health = max(0, min(100, self.health))
        self.energy = max(0, min(100, self.energy))
        self.hunger = max(0, min(100, self.hunger))
        self.morale = max(0, min(100, self.morale))

    def is_dead(self):
        return self.health <= 0

    def set_stats(self, health, energy, hunger, morale):
        self.health = health
        self.energy = energy
        self.hunger = hunger
        self.morale = morale

    def add_item(self, item, amount=1):
        if item in self.inventory:
            self.inventory[item] += amount
        else:
            self.inventory[item] = amount

    def remove_item(self, item, amount=1):
        if item in self.inventory:
            self.inventory[item] -= amount

            if self.inventory[item] <= 0:
                del self.inventory[item]

    def has_item(self, item):
        return item in self.inventory

    def use_food(self):
        if self.has_item("Food Rations"):
            self.remove_item("Food Rations", 1)
            self.update_stats(hunger=-25, morale=5, energy=5)
            return "You ate a food ration. Hunger decreased."
        return "You have no food rations left."

    def use_bandage(self):
        if self.has_item("Bandages"):
            self.remove_item("Bandages", 1)
            self.update_stats(health=25, morale=3)
            return "You used a bandage. Health increased."
        return "You have no bandages left." 

    def set_inventory(self, inventory):
        self.inventory = inventory           