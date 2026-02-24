import pygame, sys, random
from pygame.math import Vector2  # Tipo especial do pygame para guardar posições (x, y)

# =========================================================
# 1) CONFIGURAÇÕES INICIAIS
# =========================================================

pygame.init()  # Inicia todos os módulos do pygame

# Fontes usadas nos textos do jogo
tile_font = pygame.font.Font(None, 40)
score_font = pygame.font.Font(None, 30)

# Cores em RGB (Red, Green, Blue)
GREEN = (173, 204, 96)
DARK_GREEN = (43, 51, 24)

#Cores da cobrinha
snake_colors = [
    (43, 51, 24),
    (0, 200, 0),
    (200, 0, 0),
    (0, 100, 255),
    (255, 200, 0)
]

# Configurações do tabuleiro
cell_size = 20          # tamanho de cada quadrado do grid
number_of_cells = 25    # quantidade de quadrados por linha/coluna
OFFSET = 40             # espaço extra para bordas e textos

# =========================================================
# 2) CLASSE COMIDA
# =========================================================

class Food:
    def __init__(self, snake_body):
        # Ao criar a comida, escolhe posição aleatória que não esteja na cobra
        self.position = self.generate_random_pos(snake_body)

    def draw(self):
        # Cria um retângulo na posição da comida
        food_rect = pygame.Rect(
            OFFSET + self.position.x * cell_size,
            OFFSET + self.position.y * cell_size,
            cell_size,
            cell_size
        )

        # Desenha a imagem da comida na tela
        screen.blit(food_surface, food_rect)

    def generate_random_cell(self):
        # Escolhe posição aleatória dentro do grid
        x = random.randint(0, number_of_cells - 1)
        y = random.randint(0, number_of_cells - 1)
        return Vector2(x, y)

    def generate_random_pos(self, snake_body):
        # Garante que a comida NÃO nasça em cima da cobra
        position = self.generate_random_cell()

        while position in snake_body:
            position = self.generate_random_cell()

        return position


# =========================================================
# 3) CLASSE COBRA
# =========================================================

class Snake:
    def __init__(self):

        # Corpo inicial da cobra (3 segmentos)
        self.body = [Vector2(6, 9), Vector2(5, 9), Vector2(4, 9)]

        # Direção inicial (indo para direita)
        self.direction = Vector2(1, 0)

        # Variável que controla se a cobra vai crescer
        self.add_segment = False

        #A cor escolhida para a cobra
        self.color = snake_colors[0]

        # Sons
        self.eat_sound = pygame.mixer.Sound("jogo_da_cobrinha/Sounds/eat.mp3")
        self.wall_hit_sound = pygame.mixer.Sound("jogo_da_cobrinha/Sounds/wall.mp3")

    def draw(self):
        # Desenha cada parte do corpo da cobra
        for segment in self.body:
            segment_rect = pygame.Rect(
                OFFSET + segment.x * cell_size,
                OFFSET + segment.y * cell_size,
                cell_size,
                cell_size
            )

            pygame.draw.rect(screen, self.color, segment_rect, 0, 7)
            # 0 = preenchido
            # 7 = arredondamento das bordas

    def update(self):
        # Move a cobra:
        # adiciona nova cabeça na direção atual
        self.body.insert(0, self.body[0] + self.direction)

        if self.add_segment:
            # Se comeu comida, cresce (não removemos a cauda)
            self.add_segment = False
        else:
            # Senão, removemos o último pedaço para simular movimento
            self.body = self.body[:-1]

    def reset(self):
        # Volta ao estado inicial quando perde
        self.body = [Vector2(6,9), Vector2(5,9), Vector2(4,9)]
        self.direction = Vector2(1, 0)


# =========================================================
# 4) CLASSE PRINCIPAL DO JOGO
# =========================================================

class Game:
    def __init__(self):
        self.snake = Snake()
        self.food = Food(self.snake.body)
        self.state = "MENU"
        self.score = 0

    def draw(self):
        # Desenha elementos na tela
        self.food.draw()
        self.snake.draw()

    def update(self):
        # Só roda a lógica se o jogo estiver ativo
        if self.state == "RUNNING":
            self.snake.update()
            self.check_collision_with_food()
            self.collision_with_edges()
            self.check_collision_with_tail()

    def check_collision_with_food(self):
        # Se a cabeça da cobra estiver na comida
        if self.snake.body[0] == self.food.position:
            self.food.position = self.food.generate_random_pos(self.snake.body)
            self.snake.add_segment = True
            self.score += 1
            self.snake.eat_sound.play()

    def collision_with_edges(self):
        # Se sair da tela = perdeu
        if self.snake.body[0].x == number_of_cells or self.snake.body[0].x == -1:
            self.game_over()

        if self.snake.body[0].y == number_of_cells or self.snake.body[0].y == -1:
            self.game_over()

    def check_collision_with_tail(self):
        # Se a cabeça encostar no próprio corpo = perdeu
        headless_body = self.snake.body[1:]

        if self.snake.body[0] in headless_body:
            self.game_over()

    def game_over(self):
        # Reinicia jogo
        self.snake.reset()
        self.food.position = self.food.generate_random_pos(self.snake.body)
        self.state = "GAME_OVER"
        self.score = 0
        self.snake.wall_hit_sound.play()


# =========================================================
# 5) CRIAÇÃO DA JANELA
# =========================================================

screen_width = 2 * OFFSET + cell_size * number_of_cells
screen_height = 2 * OFFSET + cell_size * number_of_cells

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Jogo da Cobrinha")

clock = pygame.time.Clock()
game = Game()

# Carrega imagem da comida
food_surface = pygame.image.load("jogo_da_cobrinha/Graphics/food.png")

# Evento que faz a cobra andar automaticamente
SNAKE_UPDATE = pygame.USEREVENT
pygame.time.set_timer(SNAKE_UPDATE, 200)  # 200ms = velocidade

#Cria botões para o menu
color_buttons = []

for i, color in enumerate(snake_colors):
    rect = pygame.Rect(100 + i*60, 200, 50, 50)
    color_buttons.append((rect, color))


# =========================================================
# 6) LOOP PRINCIPAL DO JOGO
# =========================================================

while True:

    # -------- EVENTOS --------
    for event in pygame.event.get():

        # Movimento automático da cobra
        if event.type == SNAKE_UPDATE:
            game.update()

        # Fechar jogo
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN:
            if game.state == "MENU":
                for rect, color in color_buttons:
                    if rect.collidepoint(event.pos):
                        game.snake.color = color
                        game.state = "RUNNING"

            elif game.state == "GAME_OVER":
                game.state = "MENU"
                

        # Controles do teclado
        if event.type == pygame.KEYDOWN:

            # Se jogo parado, qualquer tecla reinicia
            if game.state == "STOPPED":
                game.state = "RUNNING"

            # Impede voltar direto (ex: cima → baixo)
            if event.key == pygame.K_UP and game.snake.direction.y != 1:
                game.snake.direction = Vector2(0, -1)

            if event.key == pygame.K_DOWN and game.snake.direction.y != -1:
                game.snake.direction = Vector2(0, 1)

            if event.key == pygame.K_LEFT and game.snake.direction.x != 1:
                game.snake.direction = Vector2(-1, 0)

            if event.key == pygame.K_RIGHT and game.snake.direction.x != -1:
                game.snake.direction = Vector2(1, 0)


    # -------- DESENHO --------
    screen.fill(GREEN)

    # Moldura ao redor do jogo
    pygame.draw.rect(
        screen,
        DARK_GREEN,
        (OFFSET-5, OFFSET-5, cell_size*number_of_cells + 10, cell_size*number_of_cells + 10),
        5
    )

    if game.state == "MENU":
        title = tile_font.render("Escolha a cor da cobra", True, DARK_GREEN)
        screen.blit(title, (100, 100))

        for rect, color in color_buttons:
            pygame.draw.rect(screen, color, rect)

    elif game.state == "RUNNING":
        game.draw()

    elif game.state == "GAME_OVER":
        text = tile_font.render("Você perdeu! Clique para reiniciar", True, DARK_GREEN)
        screen.blit(text, (60, 200))

    # Textos
    title_surface = tile_font.render("Jogo da Cobrinha", True, DARK_GREEN)
    score_surface = score_font.render(f"Pontos: {game.score}", True, DARK_GREEN)

    screen.blit(title_surface, (OFFSET - 5, 5))
    screen.blit(score_surface, (OFFSET - 5, OFFSET + cell_size * number_of_cells + 10))

    # Atualiza tela
    pygame.display.update()

    # Limita FPS
    clock.tick(60)