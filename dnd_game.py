#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
龙与地下城风格的角色扮演游戏
D&D Style RPG Game
"""

import json
import os
import random
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional
from enum import Enum

# ==================== 枚举定义 ====================

class CharacterClass(Enum):
    """职业"""
    WARRIOR = "战士"
    MAGE = "法师"
    ROGUE = "盗贼"
    CLERIC = "牧师"
    RANGER = "游侠"

class Race(Enum):
    """种族"""
    HUMAN = "人类"
    ELF = "精灵"
    DWARF = "矮人"
    HALFLING = "半身人"
    DRAGONBORN = "龙裔"

class ItemType(Enum):
    """物品类型"""
    WEAPON = "武器"
    ARMOR = "护甲"
    POTION = "药水"
    QUEST = "任务物品"

class MonsterType(Enum):
    """怪物类型"""
    GOBLIN = "地精"
    ORC = "兽人"
    SKELETON = "骷髅"
    DRAGON = "龙"
    TROLL = "巨魔"

# ==================== 数据类 ====================

@dataclass
class Attribute:
    """属性值"""
    strength: int = 10      # 力量
    dexterity: int = 10     # 敏捷
    constitution: int = 10  # 体质
    intelligence: int = 10  # 智力
    wisdom: int = 10        # 感知
    charisma: int = 10      # 魅力

    def get_modifier(self, attr_name: str) -> int:
        """获取属性修正值"""
        value = getattr(self, attr_name)
        return (value - 10) // 2

@dataclass
class Item:
    """物品"""
    name: str
    item_type: ItemType
    damage: int = 0         # 伤害（武器）
    armor_class: int = 0    # 护甲等级
    healing: int = 0        # 治疗量（药水）
    value: int = 0          # 价值

@dataclass
class Monster:
    """怪物"""
    name: str
    monster_type: MonsterType
    hp: int
    max_hp: int
    ac: int                 # 护甲等级
    damage: int
    xp_reward: int
    loot: Optional[Item] = None

@dataclass
class Character:
    """角色"""
    name: str
    char_class: CharacterClass
    race: Race
    level: int = 1
    experience: int = 0
    hp: int = 0
    max_hp: int = 0
    mana: int = 0
    max_mana: int = 0
    attributes: Attribute = None
    inventory: List[Item] = None
    equipped_weapon: Optional[Item] = None
    equipped_armor: Optional[Item] = None
    skills: Dict[str, int] = None
    quests: List[str] = None
    gold: int = 0

    def __post_init__(self):
        if self.attributes is None:
            self.attributes = self._generate_attributes()
        if self.inventory is None:
            self.inventory = []
        if self.skills is None:
            self.skills = self._generate_skills()
        if self.quests is None:
            self.quests = []
        
        self._calculate_hp_mana()
        self._equip_starting_gear()

    def _generate_attributes(self) -> Attribute:
        """生成属性（4d6 drop lowest）"""
        def roll_attribute():
            rolls = [random.randint(1, 6) for _ in range(4)]
            rolls.sort()
            return sum(rolls[1:])  # 去掉最低的

        return Attribute(
            strength=roll_attribute(),
            dexterity=roll_attribute(),
            constitution=roll_attribute(),
            intelligence=roll_attribute(),
            wisdom=roll_attribute(),
            charisma=roll_attribute()
        )

    def _generate_skills(self) -> Dict[str, int]:
        """生成技能"""
        base_skills = {
            "攻击": 0,
            "防御": 0,
            "魔法": 0,
            "潜行": 0,
            "说服": 0,
            "感知": 0,
        }
        
        # 根据职业加成
        if self.char_class == CharacterClass.WARRIOR:
            base_skills["攻击"] += 3
            base_skills["防御"] += 2
        elif self.char_class == CharacterClass.MAGE:
            base_skills["魔法"] += 3
            base_skills["防御"] += 1
        elif self.char_class == CharacterClass.ROGUE:
            base_skills["潜行"] += 3
            base_skills["攻击"] += 2
        elif self.char_class == CharacterClass.CLERIC:
            base_skills["魔法"] += 2
            base_skills["防御"] += 2
        elif self.char_class == CharacterClass.RANGER:
            base_skills["攻击"] += 2
            base_skills["潜行"] += 2
        
        return base_skills

    def _calculate_hp_mana(self):
        """计算 HP 和 Mana"""
        con_mod = self.attributes.get_modifier("constitution")
        int_mod = self.attributes.get_modifier("intelligence")
        
        if self.char_class == CharacterClass.WARRIOR:
            self.max_hp = 12 + con_mod * self.level
            self.max_mana = 0
        elif self.char_class == CharacterClass.MAGE:
            self.max_hp = 6 + con_mod * self.level
            self.max_mana = 20 + int_mod * self.level
        elif self.char_class == CharacterClass.ROGUE:
            self.max_hp = 8 + con_mod * self.level
            self.max_mana = 0
        elif self.char_class == CharacterClass.CLERIC:
            self.max_hp = 10 + con_mod * self.level
            self.max_mana = 15 + int_mod * self.level
        elif self.char_class == CharacterClass.RANGER:
            self.max_hp = 10 + con_mod * self.level
            self.max_mana = 5 + int_mod * self.level
        
        self.hp = self.max_hp
        self.mana = self.max_mana

    def _equip_starting_gear(self):
        """装备初始装备"""
        if self.char_class == CharacterClass.WARRIOR:
            weapon = Item("长剑", ItemType.WEAPON, damage=8)
            armor = Item("铁甲", ItemType.ARMOR, armor_class=16)
        elif self.char_class == CharacterClass.MAGE:
            weapon = Item("法杖", ItemType.WEAPON, damage=4)
            armor = Item("布衣", ItemType.ARMOR, armor_class=12)
        elif self.char_class == CharacterClass.ROGUE:
            weapon = Item("匕首", ItemType.WEAPON, damage=6)
            armor = Item("皮甲", ItemType.ARMOR, armor_class=14)
        elif self.char_class == CharacterClass.CLERIC:
            weapon = Item("圣锤", ItemType.WEAPON, damage=6)
            armor = Item("链甲", ItemType.ARMOR, armor_class=15)
        elif self.char_class == CharacterClass.RANGER:
            weapon = Item("长弓", ItemType.WEAPON, damage=7)
            armor = Item("皮甲", ItemType.ARMOR, armor_class=14)
        
        self.equipped_weapon = weapon
        self.equipped_armor = armor
        self.inventory.append(weapon)
        self.inventory.append(armor)
        self.inventory.append(Item("治疗药水", ItemType.POTION, healing=10))
        self.gold = 50

    def get_ac(self) -> int:
        """获取护甲等级"""
        base_ac = 10
        if self.equipped_armor:
            base_ac = self.equipped_armor.armor_class
        dex_mod = self.attributes.get_modifier("dexterity")
        return base_ac + dex_mod

    def get_attack_bonus(self) -> int:
        """获取攻击加成"""
        str_mod = self.attributes.get_modifier("strength")
        dex_mod = self.attributes.get_modifier("dexterity")
        
        if self.char_class == CharacterClass.ROGUE:
            return dex_mod + self.level // 2
        else:
            return str_mod + self.level // 2

    def get_damage(self) -> int:
        """获取伤害"""
        if not self.equipped_weapon:
            return 1
        
        str_mod = self.attributes.get_modifier("strength")
        base_damage = self.equipped_weapon.damage + str_mod
        return max(1, base_damage)

    def take_damage(self, damage: int):
        """受伤"""
        self.hp = max(0, self.hp - damage)

    def heal(self, amount: int):
        """治疗"""
        self.hp = min(self.max_hp, self.hp + amount)

    def gain_xp(self, xp: int):
        """获得经验"""
        self.experience += xp
        xp_needed = 1000 * self.level
        if self.experience >= xp_needed:
            self.level_up()

    def level_up(self):
        """升级"""
        self.level += 1
        self.experience = 0
        self._calculate_hp_mana()
        self.hp = self.max_hp
        self.mana = self.max_mana
        print(f"\n🎉 升级了！现在是 {self.level} 级")

    def to_dict(self) -> dict:
        """转换为字典（用于保存）"""
        data = asdict(self)
        data['char_class'] = self.char_class.name
        data['race'] = self.race.name
        data['attributes'] = asdict(self.attributes)
        data['inventory'] = [
            {
                'name': item.name,
                'item_type': item.item_type.name,
                'damage': item.damage,
                'armor_class': item.armor_class,
                'healing': item.healing,
                'value': item.value
            }
            for item in self.inventory
        ]
        if self.equipped_weapon:
            data['equipped_weapon'] = {
                'name': self.equipped_weapon.name,
                'item_type': self.equipped_weapon.item_type.name,
                'damage': self.equipped_weapon.damage,
                'armor_class': self.equipped_weapon.armor_class,
                'healing': self.equipped_weapon.healing,
                'value': self.equipped_weapon.value
            }
        if self.equipped_armor:
            data['equipped_armor'] = {
                'name': self.equipped_armor.name,
                'item_type': self.equipped_armor.item_type.name,
                'damage': self.equipped_armor.damage,
                'armor_class': self.equipped_armor.armor_class,
                'healing': self.equipped_armor.healing,
                'value': self.equipped_armor.value
            }
        return data

# ==================== 游戏引擎 ====================

class Game:
    """游戏主类"""
    
    def __init__(self):
        self.character: Optional[Character] = None
        self.save_file = "character_save.json"
        self.monsters = self._create_monsters()
        self.current_location = "城镇"
        self.game_over = False

    def _create_monsters(self) -> Dict[str, Monster]:
        """创建怪物"""
        return {
            "地精": Monster("地精", MonsterType.GOBLIN, 8, 8, 12, 4, 50, Item("地精匕首", ItemType.WEAPON, damage=3)),
            "兽人": Monster("兽人", MonsterType.ORC, 15, 15, 13, 6, 100, Item("兽人战斧", ItemType.WEAPON, damage=8)),
            "骷髅": Monster("骷髅", MonsterType.SKELETON, 10, 10, 12, 5, 75, Item("骨剑", ItemType.WEAPON, damage=5)),
            "巨魔": Monster("巨魔", MonsterType.TROLL, 25, 25, 14, 8, 200, Item("巨魔棍棒", ItemType.WEAPON, damage=10)),
            "龙": Monster("龙", MonsterType.DRAGON, 50, 50, 16, 12, 500, Item("龙鳞", ItemType.ARMOR, armor_class=18)),
        }

    def create_character(self):
        """创建角色"""
        print("\n" + "="*50)
        print("欢迎来到龙与地下城世界！")
        print("="*50)
        
        # 输入名字
        name = input("\n请输入你的角色名字: ").strip()
        if not name:
            name = "冒险者"
        
        # 选择种族
        print("\n选择种族:")
        for i, race in enumerate(Race, 1):
            print(f"{i}. {race.value}")
        race_choice = input("选择 (1-5): ").strip()
        race = list(Race)[int(race_choice) - 1] if race_choice.isdigit() and 1 <= int(race_choice) <= 5 else Race.HUMAN
        
        # 选择职业
        print("\n选择职业:")
        for i, char_class in enumerate(CharacterClass, 1):
            print(f"{i}. {char_class.value}")
        class_choice = input("选择 (1-5): ").strip()
        char_class = list(CharacterClass)[int(class_choice) - 1] if class_choice.isdigit() and 1 <= int(class_choice) <= 5 else CharacterClass.WARRIOR
        
        self.character = Character(name, char_class, race)
        self.show_character_info()

    def show_character_info(self):
        """显示角色信息"""
        c = self.character
        print("\n" + "="*50)
        print(f"角色: {c.name}")
        print(f"种族: {c.race.value} | 职业: {c.char_class.value}")
        print(f"等级: {c.level} | 经验: {c.experience}")
        print(f"HP: {c.hp}/{c.max_hp} | Mana: {c.mana}/{c.max_mana}")
        print(f"护甲等级: {c.get_ac()}")
        print(f"攻击加成: +{c.get_attack_bonus()} | 伤害: {c.get_damage()}")
        print(f"金币: {c.gold}")
        print("="*50)

    def show_attributes(self):
        """显示属性"""
        attr = self.character.attributes
        print("\n属性:")
        print(f"力量 (STR): {attr.strength} ({attr.get_modifier('strength'):+d})")
        print(f"敏捷 (DEX): {attr.dexterity} ({attr.get_modifier('dexterity'):+d})")
        print(f"体质 (CON): {attr.constitution} ({attr.get_modifier('constitution'):+d})")
        print(f"智力 (INT): {attr.intelligence} ({attr.get_modifier('intelligence'):+d})")
        print(f"感知 (WIS): {attr.wisdom} ({attr.get_modifier('wisdom'):+d})")
        print(f"魅力 (CHA): {attr.charisma} ({attr.get_modifier('charisma'):+d})")

    def show_inventory(self):
        """显示背包"""
        print("\n背包:")
        if not self.character.inventory:
            print("背包是空的")
            return
        
        for i, item in enumerate(self.character.inventory, 1):
            equipped = ""
            if item == self.character.equipped_weapon:
                equipped = " [已装备-武器]"
            elif item == self.character.equipped_armor:
                equipped = " [已装备-护甲]"
            print(f"{i}. {item.name} ({item.item_type.value}){equipped}")

    def show_skills(self):
        """显示技能"""
        print("\n技能:")
        for skill, level in self.character.skills.items():
            print(f"{skill}: +{level}")

    def explore(self):
        """探险"""
        print("\n" + "="*50)
        print("你在探险中遇到了怪物！")
        print("="*50)
        
        monster_name = random.choice(list(self.monsters.keys()))
        monster = self.monsters[monster_name]
        
        # 创建怪物副本
        current_monster = Monster(
            monster.name,
            monster.monster_type,
            monster.hp,
            monster.max_hp,
            monster.ac,
            monster.damage,
            monster.xp_reward,
            monster.loot
        )
        
        self.battle(current_monster)

    def battle(self, monster: Monster):
        """战斗"""
        print(f"\n⚔️ 战斗开始！对手: {monster.name}")
        print(f"怪物 HP: {monster.hp}/{monster.max_hp}")
        
        while self.character.hp > 0 and monster.hp > 0:
            print("\n" + "-"*40)
            print(f"你的 HP: {self.character.hp}/{self.character.max_hp}")
            print(f"怪物 HP: {monster.hp}/{monster.max_hp}")
            print("\n选择行动:")
            print("1. 攻击")
            print("2. 防御")
            print("3. 使用药水")
            print("4. 逃跑")
            
            choice = input("选择 (1-4): ").strip()
            
            if choice == "1":
                self.player_attack(monster)
            elif choice == "2":
                self.player_defend(monster)
            elif choice == "3":
                self.use_potion()
                monster.hp -= random.randint(1, 3)  # 怪物趁机攻击
            elif choice == "4":
                if random.random() > 0.5:
                    print("你成功逃脱了！")
                    return
                else:
                    print("逃脱失败！")
            
            # 怪物反击
            if monster.hp > 0:
                self.monster_attack(monster)
        
        if self.character.hp <= 0:
            print("\n💀 你被击败了...")
            self.game_over = True
        else:
            print(f"\n🎉 你击败了 {monster.name}！")
            self.character.gain_xp(monster.xp_reward)
            self.character.gold += random.randint(10, 50)
            if monster.loot:
                print(f"获得物品: {monster.loot.name}")
                self.character.inventory.append(monster.loot)

    def player_attack(self, monster: Monster):
        """玩家攻击"""
        attack_roll = random.randint(1, 20) + self.character.get_attack_bonus()
        
        if attack_roll >= monster.ac:
            damage = self.character.get_damage() + random.randint(1, 6)
            monster.hp -= damage
            print(f"✓ 命中！造成 {damage} 伤害")
        else:
            print("✗ 未命中")

    def player_defend(self, monster: Monster):
        """玩家防御"""
        print("你进入防御姿态")
        defense_bonus = 5
        attack_roll = random.randint(1, 20) + monster.damage - defense_bonus
        
        if attack_roll >= self.character.get_ac():
            damage = max(1, monster.damage - 3)
            self.character.take_damage(damage)
            print(f"怪物攻击命中，造成 {damage} 伤害")
        else:
            print("怪物的攻击被你挡住了！")

    def monster_attack(self, monster: Monster):
        """怪物攻击"""
        attack_roll = random.randint(1, 20) + 2
        
        if attack_roll >= self.character.get_ac():
            damage = monster.damage + random.randint(1, 4)
            self.character.take_damage(damage)
            print(f"怪物攻击命中，造成 {damage} 伤害")
        else:
            print("怪物的攻击未命中")

    def use_potion(self):
        """使用药水"""
        potions = [item for item in self.character.inventory if item.item_type == ItemType.POTION]
        
        if not potions:
            print("你没有药水")
            return
        
        potion = potions[0]
        self.character.heal(potion.healing)
        self.character.inventory.remove(potion)
        print(f"使用了 {potion.name}，恢复 {potion.healing} HP")

    def save_character(self):
        """保存角色"""
        if not self.character:
            print("没有角色可保存")
            return
        
        with open(self.save_file, 'w', encoding='utf-8') as f:
            json.dump(self.character.to_dict(), f, ensure_ascii=False, indent=2)
        print(f"角色已保存到 {self.save_file}")

    def load_character(self):
        """加载角色"""
        if not os.path.exists(self.save_file):
            print("没有保存的角色")
            return False
        
        with open(self.save_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 重建角色对象
        char_class = CharacterClass[data['char_class']]
        race = Race[data['race']]
        
        self.character = Character(
            name=data['name'],
            char_class=char_class,
            race=race,
            level=data['level'],
            experience=data['experience'],
            hp=data['hp'],
            max_hp=data['max_hp'],
            mana=data['mana'],
            max_mana=data['max_mana'],
            gold=data['gold']
        )
        
        # 恢复属性
        attr_data = data['attributes']
        self.character.attributes = Attribute(**attr_data)
        
        # 恢复背包
        self.character.inventory = []
        for item_data in data['inventory']:
            item = Item(
                name=item_data['name'],
                item_type=ItemType[item_data['item_type']],
                damage=item_data['damage'],
                armor_class=item_data['armor_class'],
                healing=item_data['healing'],
                value=item_data['value']
            )
            self.character.inventory.append(item)
        
        # 恢复装备
        if data['equipped_weapon']:
            weapon_data = data['equipped_weapon']
            self.character.equipped_weapon = Item(
                name=weapon_data['name'],
                item_type=ItemType[weapon_data['item_type']],
                damage=weapon_data['damage'],
                armor_class=weapon_data['armor_class'],
                healing=weapon_data['healing'],
                value=weapon_data['value']
            )
        
        if data['equipped_armor']:
            armor_data = data['equipped_armor']
            self.character.equipped_armor = Item(
                name=armor_data['name'],
                item_type=ItemType[armor_data['item_type']],
                damage=armor_data['damage'],
                armor_class=armor_data['armor_class'],
                healing=armor_data['healing'],
                value=armor_data['value']
            )
        
        print(f"已加载角色: {self.character.name}")
        return True

    def main_menu(self):
        """主菜单"""
        while not self.game_over:
            print("\n" + "="*50)
            print("主菜单")
            print("="*50)
            print("1. 查看角色信息")
            print("2. 查看属性")
            print("3. 查看背包")
            print("4. 查看技能")
            print("5. 探险")
            print("6. 保存游戏")
            print("7. 退出")
            
            choice = input("选择 (1-7): ").strip()
            
            if choice == "1":
                self.show_character_info()
            elif choice == "2":
                self.show_attributes()
            elif choice == "3":
                self.show_inventory()
            elif choice == "4":
                self.show_skills()
            elif choice == "5":
                self.explore()
            elif choice == "6":
                self.save_character()
            elif choice == "7":
                print("感谢游玩！再见！")
                break

    def run(self):
        """运行游戏"""
        print("\n" + "="*50)
        print("龙与地下城 - 角色扮演游戏")
        print("="*50)
        print("1. 新建角色")
        print("2. 加载角色")
        
        choice = input("选择 (1-2): ").strip()
        
        if choice == "1":
            self.create_character()
        elif choice == "2":
            if not self.load_character():
                self.create_character()
        else:
            self.create_character()
        
        self.main_menu()

# ==================== 主程序 ====================

if __name__ == "__main__":
    game = Game()
    game.run()
