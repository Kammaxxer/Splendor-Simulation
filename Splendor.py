import array
import os
import sys
import pygame
import csv

import self
from itertools import combinations
from PIL import Image, ImageDraw
import cv2


pygame.init()
screen = pygame.display.set_mode((1650, 920))






original = pygame.image.load('CardTemplate.png').convert_alpha()

atlas = []
tile_width = 120
tile_height = 120

graphics = Image.open('Grafika4.png').convert('RGBA')
rows = graphics.height // tile_height
cols = graphics.width // tile_width


for i in range(rows):
    row = []
    for j in range(cols):
        tile = graphics.crop((j * tile_width, i * tile_height, (j + 1) * tile_width, (i + 1) * tile_height))
        mode = tile.mode
        size = tile.size
        data = tile.tobytes()
        surface = pygame.image.fromstring(tile.tobytes(), tile.size, 'RGBA').convert_alpha()
        row.append(surface)
    atlas.append(row)

icons = []
for row in atlas:
    icon_row = []
    for img in row:
        scaled = pygame.transform.smoothscale(img, (50, 50))
        icon_row.append(scaled)
    icons.append(icon_row)



class Card(pygame.sprite.Sprite):
    def __init__(self, w, h, Tier, Color, PV, Black, Blue, Green, Red, White, *groups):
        super().__init__(*groups)
        self.base_image = pygame.transform.smoothscale(original, (w, h))
        self.image = self.base_image.copy()
        self.rect = self.base_image.get_rect()
        self.w = w
        self.h = h
        self.Tier = Tier
        self.Color = Color
        self.Points = PV
        self.Black = Black
        self.Blue = Blue
        self.Green = Green
        self.Red = Red
        self.White = White
        self.noble = None
        self.cost = {
            "Black": self.Black,
            "Blue": self.Blue,
            "Green": self.Green,
            "Red": self.Red,
            "White": self.White
        } #emeralds, diamonds, sapphires, onyx, ruby
        self.dragging = False
        self.offset_x = 0
        self.offset_y = 0

    def draw(self, surface):
        self.image = self.base_image.copy()
        color_icon = {
            "Green": icons[0][1],
            "Blue": icons[0][2],
            "Black": icons[0][3],
            "Red": icons[0][4],
            "White": icons[0][5],
        }
        if self.Color in color_icon:
            self.image.blit(color_icon[self.Color], (110, 5))
        y_offset = 75
        for color, value in self.cost.items():
            if value > 0: #Wybranie ikonki zależnie od value działa
                self.image.blit(color_icon[color], (0, y_offset))
                self.image.blit(icons[1][value], (0, y_offset))
                y_offset += 40
        #if self.Points > 0:
        self.image.blit(icons[1][self.Points], (0, 5))
        surface.blit(self.image, self.rect)
        #pygame.display.update()

    #def move(self, x, y):
        #self.rect.x = x
        #self.rect.y = y

    #def update(self):
        #mouse_x, mouse_y = pygame.mouse.get_pos()

        #if pygame.mouse.get_pressed()[0]:

            #if not self.dragging:
                #if self.rect.collidepoint(mouse_x, mouse_y):
                    #self.dragging = True
                    #self.offset_x = self.rect.x - mouse_x
                    #self.offset_y = self.rect.y - mouse_y

            #if self.dragging:
               #self.rect.x = mouse_x + self.offset_x
                #self.rect.y = mouse_y + self.offset_y

        #else:
            #self.dragging = False



class Move:
    def __init__(self, thing, action):
        #self.value = 0
        self.WhatToDo = None #1 take, 2 play, 3 reserve
        self.WhatThing = None #1 Card, 2 Resource
        self.Thing = thing
        self.Action = action
        #self.HowManyTake = 0
        #self.number = 0
        #self.card = None

# def GenerateMoves(list):
#     Moves = []
#     for element in list:
#         Moves.append(Move())
#         if Moves[element.number].type == Card:
#             Moves[element.number].what = 1
#             Moves[element.number][1].type = 'Take'
#             Moves[element.number][2].type = 'Play'
#             Moves[element.number][3].type = 'Reserve'
#         else:
#             Moves[element.number].what = 2
#             Moves[element.number][1].type = 'Take'
#             Moves[element.number][2].HowManyTake = 2
#             Moves[element.number][3].HowManyTake = 3
#     return Moves


# class Strategy:
#     def __init__(self):
#         pass
#
#     def makeMove(self, players, currentPlayer):
#         pass


class Player:
    def __init__(self, number, strategy):
        self.number = number
        self.strategy = strategy
        self.points = 0
        self.cards = []
        self.reserved = []
        self.resources = {
            "Green": 0,
            "Blue": 0,
            "Black": 0,
            "Red": 0,
            "White": 0
        }
        self.nobles = []

    def IsMoveLegal(self, moves):
        pass

    # Ocena karty
    def EvaluateCard(self, card):
        difference = 0

        for gem in card.cost:
            missing = max(
                0,
                card.cost[gem] - self.resources[gem]
            )
            difference += missing

        return card.Points - difference

    # Ocena pobrania surowców
    def EvaluateTake(self, move, moves):

        cards = [
            key for key in moves
            if isinstance(key, Card)
        ]

        best_before = max(
            (self.EvaluateCard(card) for card in cards),
            default=0
        )

        best_after = 0

        for card in cards:
            difference = 0

            for gem in card.cost:
                missing = max(
                    0,
                    card.cost[gem]
                    - self.resources[gem]
                    - move.Thing.get(gem, 0)
                )
                difference += missing

            value = card.Points - difference

            best_after = max(best_after, value)

        return best_after - best_before

    # Ocena wszystkich ruchów
    def EvaluateMoves(self, moves):

        move_values = {}

        if self.strategy == 'Points':
            for key, move_list in moves.items():
                for move in move_list:
                    if move.Action == "play":
                        move_values[move] = self.EvaluateCard(move.Thing)
                    elif move.Action in ["Take_same", "Take_different"]:
                        move_values[move] = self.EvaluateTake(move, moves)
                    elif move.Action == "reserve":
                        move_values[move] = 0
        if self.strategy == 'Engine':
            pass
        if self.strategy == 'Ratio':
            pass
        return move_values





cards = []

with open('Splendor Cards.csv', newline='') as csvfile:
    file = csv.DictReader(csvfile)
    for row in file:
        cards.append(Card(175,242.5,int(row['Level']), row['Color'], int(row['PV']), int(row['Black']), int(row['Blue']), int(row['Green']), int(row['Red']), int(row['White'])))


class Table:
    def __init__(self, NumberOfPlayers):

        # Read from csv
        # Transfer to lists
        self.Tier_3 = []
        self.Tier_2 = []
        self.Tier_1 = []
        self.dragged_card = None
        self.NumberOfPlayers = NumberOfPlayers


        if NumberOfPlayers == 2:
            self.gems = {
                "Gold": 5,
                "Green": 4,
                "Blue": 4,
                "Black": 4,
                "Red": 4,
                "White": 4
            }
            self.NumberOfNobles = 3
            self.nobles = [Card, Card, Card]
        if NumberOfPlayers == 3:
            self.gems = {
                "Gold": 5,
                "Green": 5,
                "Blue": 5,
                "Black": 5,
                "Red": 5,
                "White": 5
            }
            self.NumberOfNobles = 4
            self.nobles = [Card, Card, Card, Card]
        if NumberOfPlayers == 4:
            self.gems = {
                "Gold": 5,
                "Green": 7,
                "Blue": 7,
                "Black": 7,
                "Red": 7,
                "White": 7
            }
            self.NumberOfNobles = 5
            self.nobles = [Card, Card, Card, Card, Card]
        self.Board = [self.gems, self.nobles, self.Tier_3, self.Tier_2, self.Tier_1]
        for element in cards:
            if element.Tier == 3:
                self.Tier_3.append(element)
            elif element.Tier == 2:
                self.Tier_2.append(element)
            elif element.Tier == 1:
                self.Tier_1.append(element)
        self.draw_order = self.Tier_1 + self.Tier_2 + self.Tier_3
        self.mouse_was_pressed = False

    def GenerateMoves(self, cards, gems):
        Moves = {}

        # Ruchy dotyczące kart
        for card in cards:
            Moves[card] = [
                Move(card, "take"),
                Move(card, "play"),
                Move(card, "reserve")
            ]
        # Dostępne kolory surowców
        colors = ["Green", "Blue", "Black", "Red", "White"]
        # Pobieranie 3 różnych surowców
        available_colors = [
            gem for gem in colors
            if gems[gem] > 0
        ]
        for combination in combinations(available_colors, 3):
            resources = {
                gem: 1 for gem in combination
            }
            move = Move(resources, "Take_different")
            # Każdy ruch jest osobnym kluczem
            Moves[move] = [move]
        # Pobieranie 2 takich samych surowców
        for gem in colors:
            if gems[gem] >= 4:
                resources = {gem: 2}
                move = Move(resources, "Take_same")
                Moves[move] = [move]

        return Moves

    def UpdateTable(self):
        mouse_x, mouse_y = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()[0]

        # pick up only at the moment the button goes down
        if mouse_pressed and not self.mouse_was_pressed:
            for card in reversed(self.draw_order):  # topmost first
                if card.rect.collidepoint(mouse_x, mouse_y):
                    self.dragged_card = card
                    card.dragging = True
                    card.offset_x = card.rect.x - mouse_x
                    card.offset_y = card.rect.y - mouse_y
                    # move it to the top, where it stays after dropping
                    self.draw_order.remove(card)
                    self.draw_order.append(card)
                    break

        if not mouse_pressed and self.dragged_card is not None:
            self.dragged_card.dragging = False
            self.dragged_card = None

        if self.dragged_card is not None:
            self.dragged_card.rect.x = mouse_x + self.dragged_card.offset_x
            self.dragged_card.rect.y = mouse_y + self.dragged_card.offset_y

        self.mouse_was_pressed = mouse_pressed

    def DrawTable(self, surface):
        for card in self.draw_order:
            card.draw(surface)


def DrawTable(self, surface):
    for card in self.draw_order:
        card.draw(surface)





#a = pygame.sprite.Sprite()
#r = Rectangle()
#card_1 = Card()
#card_2 = Card()
#card_3 = Card()
#card_4 = Card()
# = pygame.sprite.Group()
#srect = Card(175, 242.5, 1, 'Black', 3, 4, 2, 2, 0, 0,  g)
#srect.move(100, 100)
#srect.update()

#h = pygame.sprite.Group(card_1, card_2, card_3, card_4)

#a.rect = pygame.Rect(100, 100, 200, 200)

#srect.rect.x = 100
#srect.rect.y = 100
#card_1.rect.x = 100
#b = Table(2)
table = Table(4)
while True:
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        screen.fill((0, 0, 0))
        table.UpdateTable()
        table.DrawTable(screen)





        pygame.display.update()

