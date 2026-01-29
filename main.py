import pygame
import sys
import random
import os

# --- Constants ---
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 720
BACKGROUND_COLOR = (0, 0, 0)
BASE_FPS = 10
BLOCK_SIZE = 40

# הגדרות האפקט
DIGESTION_SCALE = 1.5
DIGESTION_TIME = 1

# הגדרות משחקיות
APPLES_TO_NEXT_LEVEL = 10
MAX_LEVELS = 10

# צבעים
SNAKE_COLOR = (0, 255, 0)
FOOD_COLOR = (255, 0, 0)
WALL_COLOR = (100, 100, 100)
TEXT_COLOR = (255, 50, 50)
SCORE_COLOR = (255, 255, 102)
PAUSE_COLOR = (200, 200, 200)
MENU_COLOR = (255, 255, 255)
VICTORY_COLOR = (0, 255, 255)

# --- Init & Setup ---
pygame.init()
try:
    pygame.mixer.init()
except:
    pass

screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Snake Master - Campaign Mode")
clock = pygame.time.Clock()

font_style = pygame.font.SysFont("bahnschrift", 25)
score_font = pygame.font.SysFont("comicsansms", 35)
title_font = pygame.font.SysFont("comicsansms", 70)


# --- Asset Loading ---
def get_asset_path(folder, filename):
    return os.path.join("assets", folder, filename)


snake_head_img = None
snake_body_img = None
food_img = None
background_img = None
wall_img = None
menu_img = None
eat_sound = None
assets_loaded = False

try:
    # טעינת תמונות
    loaded_head = pygame.image.load(get_asset_path("images", "head.png")).convert_alpha()
    loaded_body = pygame.image.load(get_asset_path("images", "body.png")).convert_alpha()
    loaded_food = pygame.image.load(get_asset_path("images", "food.png")).convert_alpha()

    loaded_bg = pygame.image.load(get_asset_path("images", "bg.png")).convert()
    background_img = pygame.transform.scale(loaded_bg, (WINDOW_WIDTH, WINDOW_HEIGHT))

    if os.path.exists(get_asset_path("images", "menu.png")):
        loaded_menu = pygame.image.load(get_asset_path("images", "menu.png")).convert()
        menu_img = pygame.transform.scale(loaded_menu, (WINDOW_WIDTH, WINDOW_HEIGHT))

    if os.path.exists(get_asset_path("images", "wall.png")):
        loaded_wall = pygame.image.load(get_asset_path("images", "wall.png")).convert_alpha()
        wall_img = pygame.transform.scale(loaded_wall, (BLOCK_SIZE, BLOCK_SIZE))

    snake_head_img = pygame.transform.scale(loaded_head, (BLOCK_SIZE, BLOCK_SIZE))
    snake_body_img = pygame.transform.scale(loaded_body, (BLOCK_SIZE, BLOCK_SIZE))
    food_img = pygame.transform.scale(loaded_food, (BLOCK_SIZE, BLOCK_SIZE))

    eat_sound = pygame.mixer.Sound(get_asset_path("sounds", "eat.wav"))
    pygame.mixer.music.load(get_asset_path("sounds", "background.mp3"))
    pygame.mixer.music.set_volume(0.5)

    assets_loaded = True
    print("Success: All assets loaded!")

except Exception as e:
    print(f"Warning: running in basic mode. Error: {e}")
    assets_loaded = False


# --- High Score Functions ---
def get_high_score():
    if not os.path.exists("highscore.txt"):
        return 0
    try:
        with open("highscore.txt", "r") as f:
            return int(f.read())
    except:
        return 0


def save_high_score(new_score):
    try:
        with open("highscore.txt", "w") as f:
            f.write(str(new_score))
    except Exception as e:
        print(f"Error saving high score: {e}")


# --- Level Logic ---
def get_level_obstacles(level):
    obstacles = []
    cols = WINDOW_WIDTH // BLOCK_SIZE
    rows = WINDOW_HEIGHT // BLOCK_SIZE

    if level == 1:
        pass

    elif level == 2:
        center_x = cols // 2
        center_y = rows // 2
        obstacles.append([(center_x - 2) * BLOCK_SIZE, (center_y - 2) * BLOCK_SIZE])
        obstacles.append([(center_x + 2) * BLOCK_SIZE, (center_y - 2) * BLOCK_SIZE])
        obstacles.append([(center_x - 2) * BLOCK_SIZE, (center_y + 2) * BLOCK_SIZE])
        obstacles.append([(center_x + 2) * BLOCK_SIZE, (center_y + 2) * BLOCK_SIZE])

    elif level == 3:
        for i in range(5, cols - 5):
            if i % 3 != 0:
                obstacles.append([i * BLOCK_SIZE, 5 * BLOCK_SIZE])
                obstacles.append([i * BLOCK_SIZE, (rows - 5) * BLOCK_SIZE])

    elif level >= 4:
        for i in range(2, 6):
            obstacles.append([i * BLOCK_SIZE, 2 * BLOCK_SIZE])
            obstacles.append([(cols - i) * BLOCK_SIZE, (rows - 3) * BLOCK_SIZE])

        if level >= 6:
            center_row = rows // 2
            for i in range(8, cols - 8):
                if i != cols // 2:
                    obstacles.append([i * BLOCK_SIZE, center_row * BLOCK_SIZE])

    return obstacles


# --- Helper Functions ---

def display_stats(total_score, level_score, level, high_score):
    score_text = score_font.render(f"Score: {total_score}", True, SCORE_COLOR)
    screen.blit(score_text, [10, 10])
    progress_text = score_font.render(f"Apples: {level_score}/{APPLES_TO_NEXT_LEVEL}", True, SCORE_COLOR)
    screen.blit(progress_text, [10, 50])
    level_text = score_font.render(f"Level: {level}", True, SCORE_COLOR)
    screen.blit(level_text, [10, 90])

    hs_text = score_font.render(f"High Score: {high_score}", True, (255, 255, 255))
    hs_rect = hs_text.get_rect()
    hs_rect.topright = (WINDOW_WIDTH - 10, 10)
    screen.blit(hs_text, hs_rect)


def message(msg, color, y_offset=0, font=font_style):
    mesg = font.render(msg, True, color)
    text_rect = mesg.get_rect(center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 + y_offset))
    screen.blit(mesg, text_rect)


def draw_game_elements(body_list, direction, digest_index, obstacles):
    for wall in obstacles:
        if assets_loaded and wall_img:
            screen.blit(wall_img, (wall[0], wall[1]))
        else:
            pygame.draw.rect(screen, WALL_COLOR, [wall[0], wall[1], BLOCK_SIZE, BLOCK_SIZE])

    if assets_loaded:
        for i, block in enumerate(body_list[:-1]):
            x, y = block[0], block[1]
            if i == digest_index:
                big_size = int(BLOCK_SIZE * DIGESTION_SCALE)
                offset = (big_size - BLOCK_SIZE) // 2
                bloated_img = pygame.transform.scale(snake_body_img, (big_size, big_size))
                screen.blit(bloated_img, (x - offset, y - offset))
            else:
                screen.blit(snake_body_img, (x, y))

        head_x, head_y = body_list[-1]
        angle = 0
        if direction == "UP":
            angle = 0
        elif direction == "DOWN":
            angle = 180
        elif direction == "LEFT":
            angle = 90
        elif direction == "RIGHT":
            angle = -90
        rotated_head = pygame.transform.rotate(snake_head_img, angle)

        head_index = len(body_list) - 1
        if head_index == digest_index:
            big_size = int(BLOCK_SIZE * DIGESTION_SCALE)
            offset = (big_size - BLOCK_SIZE) // 2
            bloated_head = pygame.transform.scale(rotated_head, (big_size, big_size))
            screen.blit(bloated_head, (head_x - offset, head_y - offset))
        else:
            screen.blit(rotated_head, (head_x, head_y))
    else:
        for i, block in enumerate(body_list):
            color = SNAKE_COLOR
            rect = [block[0], block[1], BLOCK_SIZE, BLOCK_SIZE]
            if i == digest_index:
                color = (150, 255, 150)
                offset = (BLOCK_SIZE * DIGESTION_SCALE - BLOCK_SIZE) / 2
                rect = [block[0] - offset, block[1] - offset, BLOCK_SIZE * DIGESTION_SCALE,
                        BLOCK_SIZE * DIGESTION_SCALE]
            pygame.draw.rect(screen, color, rect)


def pause_game():
    paused = True
    if assets_loaded:
        pygame.mixer.music.pause()
    while paused:
        message("GAME PAUSED", PAUSE_COLOR, -20)
        message("Press SPACE to Resume", PAUSE_COLOR, 20)
        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_p:
                    paused = False
                    if assets_loaded:
                        pygame.mixer.music.unpause()
        clock.tick(5)


# --- Screens ---

def show_victory_screen(total_score):
    waiting = True
    if assets_loaded:
        pygame.mixer.music.stop()

    while waiting:
        screen.fill((0, 0, 0))
        if assets_loaded and menu_img:
            screen.blit(menu_img, (0, 0))

        message("CONGRATULATIONS!", VICTORY_COLOR, -100, title_font)
        message("YOU BEAT THE GAME!", VICTORY_COLOR, -20, score_font)
        message(f"Final Score: {total_score}", SCORE_COLOR, 40, score_font)
        message("Press ENTER for Menu", MENU_COLOR, 120)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    waiting = False
                    main_menu()


def show_level_complete(level):
    """מסך סיום שלב - עוצר מוזיקה ומחכה לאנטר"""
    waiting = True

    # 1. עצירת המוזיקה
    if assets_loaded:
        pygame.mixer.music.stop()

    while waiting:
        screen.fill((0, 0, 0))

        # אפשר לצייר רקע אם רוצים
        if assets_loaded and background_img:
            screen.blit(background_img, (0, 0))

        # הודעה
        message(f"LEVEL {level} COMPLETE!", SCORE_COLOR, -50, title_font)
        message("Take a Breath...", MENU_COLOR, 20, score_font)
        message("Press ENTER to Start Next Level", (0, 255, 0), 80, score_font)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    waiting = False

        clock.tick(15)


def show_instructions():
    viewing = True
    while viewing:
        screen.fill((0, 0, 0))
        if assets_loaded and menu_img:
            screen.blit(menu_img, (0, 0))
        s = pygame.Surface((700, 500))
        s.set_alpha(200)
        s.fill((0, 0, 0))
        screen.blit(s, (WINDOW_WIDTH / 2 - 350, WINDOW_HEIGHT / 2 - 250))

        message("HOW TO PLAY", MENU_COLOR, -180, score_font)
        message("Eat 10 Apples to Pass Each Level", MENU_COLOR, -100)
        message("Level Ends -> Press ENTER -> Next Level", MENU_COLOR, -50)
        message("Avoid Walls & Tail", MENU_COLOR, 0)
        message("Complete Level 10 to WIN!", VICTORY_COLOR, 50)
        message("Press ESC to Back", (255, 255, 0), 150)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    viewing = False


def main_menu():
    menu_running = True
    if assets_loaded:
        try:
            pygame.mixer.music.play(-1)
        except:
            pass

    while menu_running:
        screen.fill((0, 0, 0))
        if assets_loaded and menu_img:
            screen.blit(menu_img, (0, 0))

        message("SNAKE MASTER", (0, 0, 0), -147, title_font)
        message("SNAKE MASTER", (0, 255, 0), -150, title_font)

        message("Press ENTER to Start Campaign", MENU_COLOR, 50, score_font)
        message("Press I for Instructions", MENU_COLOR, 120, score_font)
        message("Press Q to Quit", MENU_COLOR, 190, score_font)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    game_loop()
                if event.key == pygame.K_i:
                    show_instructions()
                if event.key == pygame.K_q:
                    pygame.quit()
                    sys.exit()


# --- Main Game Logic ---

def game_loop():
    game_over = False
    game_close = False

    total_score = 0
    level = 1
    high_score = get_high_score()

    def reset_snake_for_level():
        return (
            round((WINDOW_WIDTH / 2) / BLOCK_SIZE) * BLOCK_SIZE,
            round((WINDOW_HEIGHT / 2) / BLOCK_SIZE) * BLOCK_SIZE,
            0,
            0,
            [],
            1,
            None,
            0
        )

    snake_x, snake_y, x1_change, y1_change, snake_body, length_of_snake, digest_index, digest_timer = reset_snake_for_level()

    current_direction = "UP"
    level_score = 0

    obstacles = get_level_obstacles(level)

    def spawn_food(obstacles_list, snake_body_list):
        while True:
            fx = round(random.randrange(0, WINDOW_WIDTH - BLOCK_SIZE) / BLOCK_SIZE) * BLOCK_SIZE
            fy = round(random.randrange(0, WINDOW_HEIGHT - BLOCK_SIZE) / BLOCK_SIZE) * BLOCK_SIZE
            if [fx, fy] not in obstacles_list and [fx, fy] not in snake_body_list:
                return fx, fy

    food_x, food_y = spawn_food(obstacles, snake_body)

    # הפעלת מוזיקה בתחילת המשחק
    if assets_loaded:
        try:
            pygame.mixer.music.play(-1)
        except:
            pass

    while not game_over:

        while game_close == True:
            if assets_loaded:
                pygame.mixer.music.stop()
            screen.fill(BACKGROUND_COLOR)
            message("You Lost!", TEXT_COLOR, -50, title_font)
            message("Press C-Retry Level or Q-Menu", MENU_COLOR, 20)

            if total_score > high_score:
                high_score = total_score
                save_high_score(high_score)
                message("NEW HIGH SCORE!", (0, 255, 255), 70)

            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        game_over = True
                        game_close = False
                        main_menu()
                    if event.key == pygame.K_c:
                        game_close = False
                        snake_x, snake_y, x1_change, y1_change, snake_body, length_of_snake, digest_index, digest_timer = reset_snake_for_level()
                        level_score = 0
                        if assets_loaded: pygame.mixer.music.play(-1)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game_over = True
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_p:
                    pause_game()

                if event.key == pygame.K_LEFT and x1_change == 0:
                    x1_change = -BLOCK_SIZE
                    y1_change = 0
                    current_direction = "LEFT"
                elif event.key == pygame.K_RIGHT and x1_change == 0:
                    x1_change = BLOCK_SIZE
                    y1_change = 0
                    current_direction = "RIGHT"
                elif event.key == pygame.K_UP and y1_change == 0:
                    y1_change = -BLOCK_SIZE
                    x1_change = 0
                    current_direction = "UP"
                elif event.key == pygame.K_DOWN and y1_change == 0:
                    y1_change = BLOCK_SIZE
                    x1_change = 0
                    current_direction = "DOWN"

        if snake_x >= WINDOW_WIDTH or snake_x < 0 or snake_y >= WINDOW_HEIGHT or snake_y < 0:
            game_close = True

        snake_x += x1_change
        snake_y += y1_change

        snake_head = [snake_x, snake_y]
        snake_body.append(snake_head)

        if len(snake_body) > length_of_snake:
            del snake_body[0]

        for x in snake_body[:-1]:
            if x == snake_head:
                game_close = True

        if snake_head in obstacles:
            game_close = True

        if digest_index is not None:
            digest_timer -= 1
            if digest_timer <= 0:
                digest_index -= 1
                current_speed = BASE_FPS + (level - 1) * 2
                digest_timer = current_speed * DIGESTION_TIME
                if digest_index < 0:
                    digest_index = None

        if assets_loaded and background_img:
            screen.blit(background_img, (0, 0))
        else:
            screen.fill(BACKGROUND_COLOR)

        if assets_loaded:
            screen.blit(food_img, (food_x, food_y))
        else:
            pygame.draw.rect(screen, FOOD_COLOR, [food_x, food_y, BLOCK_SIZE, BLOCK_SIZE])

        draw_game_elements(snake_body, current_direction, digest_index, obstacles)

        current_speed = BASE_FPS + (level - 1) * 2

        if total_score > high_score:
            high_score = total_score

        display_stats(total_score, level_score, level, high_score)

        pygame.display.flip()

        if snake_x == food_x and snake_y == food_y:
            food_x, food_y = spawn_food(obstacles, snake_body)
            length_of_snake += 1
            total_score += 1
            level_score += 1

            digest_index = len(snake_body) - 1
            digest_timer = current_speed * DIGESTION_TIME

            if assets_loaded and eat_sound:
                eat_sound.play()

            # --- בדיקת מעבר שלב ---
            if level_score >= APPLES_TO_NEXT_LEVEL:

                # 1. מפעילים את המסך שעוצר את המוזיקה ומחכה לאנטר
                show_level_complete(level)

                level += 1
                if level > MAX_LEVELS:
                    save_high_score(total_score)
                    show_victory_screen(total_score)
                    game_over = True
                else:
                    snake_x, snake_y, x1_change, y1_change, snake_body, length_of_snake, digest_index, digest_timer = reset_snake_for_level()
                    level_score = 0
                    obstacles = get_level_obstacles(level)
                    food_x, food_y = spawn_food(obstacles, snake_body)

                    # 2. כשהשחקן לוחץ אנטר בתוך show_level_complete, הקוד ממשיך לכאן
                    # אז כאן אנחנו מפעילים את המוזיקה מחדש
                    if assets_loaded:
                        pygame.mixer.music.play(-1)

        clock.tick(current_speed)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main_menu()