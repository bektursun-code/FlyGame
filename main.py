import pygame
import random
0
40# Инициализация
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Парашютист: Бесконечный полет")
clock = pygame.time.Clock()

# Цвета
WHITE = (255, 255, 255)
BLUE = (135, 206, 235)
RED = (255, 50, 50)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)

class Cloud:
    def __init__(self, x, y):
        # Облака теперь немного разной ширины для интереса
        self.rect = pygame.Rect(x, y, random.randint(80, 140), 30)

    def draw(self):
        pygame.draw.rect(screen, WHITE, self.rect, border_radius=15)
        pygame.draw.rect(screen, GRAY, self.rect, 2, border_radius=15)

class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 30, 30)
        self.vel_y = 0
        self.jumping = False

    def jump(self):
        if not self.jumping:
            self.vel_y = -14
            self.jumping = True

    def update(self):
        self.vel_y += 0.8 # Гравитация
        self.rect.y += self.vel_y

        # Если упал за нижний край экрана — проигрыш
        if self.rect.top > HEIGHT:
            return False
        return True

    def draw(self):
        pygame.draw.rect(screen, RED, self.rect, border_radius=15)
        # Нарисуем глазки, чтобы он был милее
        pygame.draw.circle(screen, WHITE, (self.rect.x + 8, self.rect.y + 10), 4)
        pygame.draw.circle(screen, WHITE, (self.rect.x + 22, self.rect.y + 10), 4)
        pygame.draw.circle(screen, BLACK, (self.rect.x + 8, self.rect.y + 10), 2)
        pygame.draw.circle(screen, BLACK, (self.rect.x + 22, self.rect.y + 10), 2)

# Функция для создания начальных облаков
def create_starting_clouds():
    # Первое облако всегда под ногами игрока
    clouds = [Cloud(WIDTH // 2 - 50, HEIGHT - 50)]
    for i in range(1, 8):
        clouds.append(Cloud(random.randint(50, WIDTH - 150), HEIGHT - 50 - i * 90))
    return clouds

clouds = create_starting_clouds()
player = Player(WIDTH // 2 - 15, HEIGHT - 100)

score = 0
font = pygame.font.Font(None, 40)
game_over = False
running = True

# Игровой цикл
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not game_over:
                player.jump()
            if event.key == pygame.K_r and game_over:
                # Перезапуск
                clouds = create_starting_clouds()
                player = Player(WIDTH // 2 - 15, HEIGHT - 100)
                score = 0
                game_over = False

    if not game_over:
        # Управление
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.rect.x -= 6
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.rect.x += 6

        # Телепортация через края экрана
        if player.rect.right < 0:
            player.rect.left = WIDTH
        elif player.rect.left > WIDTH:
            player.rect.right = 0

        # Обновление физики игрока
        alive = player.update()

        # Проверка столкновения с облаками (только если летим вниз)
        for cloud in clouds:
            if player.vel_y > 0 and player.rect.colliderect(cloud.rect):
                if player.rect.bottom <= cloud.rect.bottom + 10:
                    player.rect.bottom = cloud.rect.top
                    player.vel_y = 0
                    player.jumping = False

        # --- МЕХАНИКА КАМЕРЫ ---
        # Если игрок поднимается выше верхней трети экрана, двигаем всё вниз
        if player.rect.y < HEIGHT // 3:
            scroll = HEIGHT // 3 - player.rect.y
            player.rect.y += scroll # Опускаем игрока визуально
            score += scroll // 10   # Начисляем очки за подъем
            for cloud in clouds:
                cloud.rect.y += scroll # Опускаем облака

        # Удаляем облака, которые ушли за нижний край экрана
        clouds = [c for c in clouds if c.rect.top < HEIGHT]

        # Добавляем новые облака сверху, если их стало мало
        while len(clouds) < 8:
            highest_cloud_y = min([c.rect.y for c in clouds])
            clouds.append(Cloud(random.randint(50, WIDTH - 150), highest_cloud_y - random.randint(80, 110)))

        # Проверка проигрыша
        if not alive:
            game_over = True

    # Отрисовка
    screen.fill(BLUE)

    for cloud in clouds:
        cloud.draw()

    player.draw()

    # Счет
    score_text = font.render(f"Счет: {score}", True, BLACK)
    screen.blit(score_text, (10, 10))

    # Экран проигрыша с затемнением
    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(150) # Прозрачность
        overlay.fill(WHITE)
        screen.blit(overlay, (0, 0))

        go_text = font.render("ИГРА ОКОНЧЕНА", True, RED)
        restart_text = font.render("Нажмите 'R' для перезапуска", True, BLACK)

        screen.blit(go_text, (WIDTH // 2 - go_text.get_width() // 2, HEIGHT // 2 - 30))
        screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 20))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()