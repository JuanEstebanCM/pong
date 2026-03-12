"""
PONG - Proyecto Final de Sexto Semestre
Videojuego clásico implementado con Python y Pygame

Controles:
- Jugador 1 (Izquierda): W (arriba), S (abajo)
- Jugador 2 (Derecha): Flecha Arriba, Flecha Abajo
- Espacio: Iniciar/Pausar juego
- R: Reiniciar juego
- ESC: Salir del juego
- M: Activar/Desactivar modo IA (Jugador 2 controlado por computadora)

Programador: Juan Esteban Castañeda Montaño - 230232003
Fecha: 11/03/2026
Version: 1.0
"""

import pygame
import sys
import random
import math

# =============================================================================
# INICIALIZACIÓN DE PYGAME
# =============================================================================
pygame.init()
pygame.mixer.init()

# =============================================================================
# CONSTANTES DEL JUEGO
# =============================================================================

# Configuración de pantalla
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colores (Paleta minimalista - Green IT: colores oscuros consumen menos energía en OLED)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (100, 100, 100)
DARK_GRAY = (50, 50, 50)
GREEN = (0, 255, 100)
RED = (255, 80, 80)
BLUE = (80, 150, 255)

# Configuración de paletas
PADDLE_WIDTH = 15
PADDLE_HEIGHT = 100
PADDLE_SPEED = 7
PADDLE_MARGIN = 30  # Distancia desde el borde de la pantalla

# Configuración de la pelota
BALL_SIZE = 15
BALL_SPEED_INITIAL = 5
BALL_SPEED_INCREMENT = 0.5  # Incremento de velocidad por cada golpe
BALL_MAX_SPEED = 12

# Configuración del juego
WINNING_SCORE = 5  # Puntos para ganar

# =============================================================================
# CLASE PADDLE (PALETA)
# =============================================================================
class Paddle:
    """
    Clase que representa una paleta del juego.
    
    Atributos:
        x (int): Posición horizontal de la paleta
        y (int): Posición vertical de la paleta
        width (int): Ancho de la paleta
        height (int): Alto de la paleta
        speed (int): Velocidad de movimiento
        color (tuple): Color RGB de la paleta
        score (int): Puntuación del jugador
    """
    
    def __init__(self, x, y, color=WHITE):
        """Inicializa una paleta en la posición especificada."""
        self.x = x
        self.y = y
        self.width = PADDLE_WIDTH
        self.height = PADDLE_HEIGHT
        self.speed = PADDLE_SPEED
        self.color = color
        self.score = 0
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def move_up(self):
        """Mueve la paleta hacia arriba si no ha llegado al borde superior."""
        if self.y > 0:
            self.y -= self.speed
            self.rect.y = self.y
    
    def move_down(self):
        """Mueve la paleta hacia abajo si no ha llegado al borde inferior."""
        if self.y < SCREEN_HEIGHT - self.height:
            self.y += self.speed
            self.rect.y = self.y
    
    def reset_position(self):
        """Reinicia la paleta a su posición vertical central."""
        self.y = SCREEN_HEIGHT // 2 - self.height // 2
        self.rect.y = self.y
    
    def draw(self, screen):
        """Dibuja la paleta en la pantalla."""
        pygame.draw.rect(screen, self.color, self.rect)
        # Efecto de borde
        pygame.draw.rect(screen, GRAY, self.rect, 2)

# =============================================================================
# CLASE BALL (PELOTA)
# =============================================================================
class Ball:
    """
    Clase que representa la pelota del juego.
    
    La pelota se mueve con velocidad en componentes x e y,
    rebota en las paredes superior e inferior, y detecta
    colisiones con las paletas.
    
    Atributos:
        x (float): Posición horizontal del centro de la pelota
        y (float): Posición vertical del centro de la pelota
        size (int): Tamaño (diámetro) de la pelota
        speed (float): Velocidad actual de la pelota
        velocity_x (float): Componente horizontal de la velocidad
        velocity_y (float): Componente vertical de la velocidad
        color (tuple): Color RGB de la pelota
    """
    
    def __init__(self):
        """Inicializa la pelota en el centro de la pantalla."""
        self.size = BALL_SIZE
        self.speed = BALL_SPEED_INITIAL
        self.color = WHITE
        self.reset()
    
    def reset(self):
        """
        Reinicia la pelota al centro de la pantalla con una dirección aleatoria.
        
        La dirección inicial se calcula usando ángulos para evitar
        trayectorias demasiado horizontales o verticales.
        """
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2
        self.speed = BALL_SPEED_INITIAL
        
        # Ángulo aleatorio entre -45 y 45 grados (hacia la derecha)
        # o entre 135 y 225 grados (hacia la izquierda)
        angle = random.uniform(-math.pi/4, math.pi/4)
        if random.choice([True, False]):
            angle += math.pi  # Invertir dirección
        
        self.velocity_x = self.speed * math.cos(angle)
        self.velocity_y = self.speed * math.sin(angle)
        
        self.rect = pygame.Rect(
            self.x - self.size // 2,
            self.y - self.size // 2,
            self.size,
            self.size
        )
    
    def move(self):
        """
        Actualiza la posición de la pelota según su velocidad.
        También maneja el rebote en las paredes superior e inferior.
        """
        self.x += self.velocity_x
        self.y += self.velocity_y
        
        # Rebote en pared superior
        if self.y - self.size // 2 <= 0:
            self.y = self.size // 2
            self.velocity_y *= -1
        
        # Rebote en pared inferior
        if self.y + self.size // 2 >= SCREEN_HEIGHT:
            self.y = SCREEN_HEIGHT - self.size // 2
            self.velocity_y *= -1
        
        # Actualizar rectángulo para colisiones
        self.rect.x = self.x - self.size // 2
        self.rect.y = self.y - self.size // 2
    
    def check_paddle_collision(self, paddle):
        """
        Verifica y maneja la colisión con una paleta.
        
        El ángulo de rebote depende de dónde golpea la pelota en la paleta:
        - Centro: rebote horizontal
        - Extremos: rebote con ángulo pronunciado
        
        Args:
            paddle (Paddle): La paleta con la que verificar colisión
            
        Returns:
            bool: True si hubo colisión, False en caso contrario
        """
        if self.rect.colliderect(paddle.rect):
            # Calcular punto de impacto relativo (-1 a 1)
            paddle_center = paddle.y + paddle.height // 2
            impact_point = (self.y - paddle_center) / (paddle.height // 2)
            impact_point = max(-1, min(1, impact_point))  # Limitar entre -1 y 1
            
            # Calcular nuevo ángulo (máximo 60 grados)
            max_angle = math.pi / 3  # 60 grados
            angle = impact_point * max_angle
            
            # Incrementar velocidad (hasta el máximo)
            self.speed = min(self.speed + BALL_SPEED_INCREMENT, BALL_MAX_SPEED)
            
            # Determinar dirección horizontal
            if self.velocity_x < 0:
                # Rebote hacia la derecha
                self.velocity_x = self.speed * math.cos(angle)
            else:
                # Rebote hacia la izquierda
                self.velocity_x = -self.speed * math.cos(angle)
            
            self.velocity_y = self.speed * math.sin(angle)
            
            # Evitar que la pelota se quede dentro de la paleta
            if paddle.x < SCREEN_WIDTH // 2:
                self.x = paddle.x + paddle.width + self.size // 2 + 1
            else:
                self.x = paddle.x - self.size // 2 - 1
            
            return True
        return False
    
    def check_score(self):
        """
        Verifica si la pelota salió por los lados (punto anotado).
        
        Returns:
            int: 1 si anotó el jugador derecho, 2 si anotó el jugador izquierdo, 0 si no hay punto
        """
        if self.x < 0:
            return 2  # Punto para jugador 2 (derecha)
        elif self.x > SCREEN_WIDTH:
            return 1  # Punto para jugador 1 (izquierda)
        return 0
    
    def draw(self, screen):
        """Dibuja la pelota en la pantalla."""
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size // 2)
        # Efecto de brillo
        pygame.draw.circle(screen, GRAY, (int(self.x), int(self.y)), self.size // 2, 2)

# =============================================================================
# CLASE AI (INTELIGENCIA ARTIFICIAL)
# =============================================================================
class AI:
    """
    Clase que controla la paleta del jugador 2 de forma automática.
    
    La IA predice la posición de la pelota y mueve la paleta
    para interceptarla, con un factor de error configurable.
    
    Atributos:
        paddle (Paddle): Referencia a la paleta controlada
        difficulty (float): Nivel de dificultad (0.0 a 1.0)
        reaction_distance (int): Distancia a la que la IA empieza a reaccionar
    """
    
    def __init__(self, paddle, difficulty=0.7):
        """
        Inicializa la IA.
        
        Args:
            paddle (Paddle): La paleta que controlará la IA
            difficulty (float): Nivel de dificultad (0.0 = fácil, 1.0 = imposible)
        """
        self.paddle = paddle
        self.difficulty = difficulty
        self.reaction_distance = SCREEN_WIDTH // 2
        self.target_y = SCREEN_HEIGHT // 2
    
    def update(self, ball):
        """
        Actualiza la posición de la paleta basándose en la pelota.
        
        La IA solo reacciona cuando la pelota se acerca y añade
        un pequeño error basado en la dificultad.
        
        Args:
            ball (Ball): La pelota del juego
        """
        # Solo reaccionar si la pelota viene hacia la IA
        if ball.velocity_x > 0 and ball.x > SCREEN_WIDTH - self.reaction_distance:
            # Predecir dónde llegará la pelota
            time_to_paddle = (self.paddle.x - ball.x) / ball.velocity_x if ball.velocity_x != 0 else 0
            predicted_y = ball.y + ball.velocity_y * time_to_paddle
            
            # Añadir error basado en dificultad
            error = (1 - self.difficulty) * 50
            self.target_y = predicted_y + random.uniform(-error, error)
        
        # Mover hacia el objetivo
        paddle_center = self.paddle.y + self.paddle.height // 2
        
        if paddle_center < self.target_y - 10:
            self.paddle.move_down()
        elif paddle_center > self.target_y + 10:
            self.paddle.move_up()

# =============================================================================
# CLASE GAME (JUEGO PRINCIPAL)
# =============================================================================
class Game:
    """
    Clase principal que controla toda la lógica del juego.
    
    Maneja el ciclo de juego, eventos, renderizado y estados.
    
    Estados del juego:
        - MENU: Pantalla de inicio
        - PLAYING: Juego en curso
        - PAUSED: Juego pausado
        - GAME_OVER: Fin del juego (alguien ganó)
    """
    
    # Estados del juego
    STATE_MENU = 0
    STATE_PLAYING = 1
    STATE_PAUSED = 2
    STATE_GAME_OVER = 3
    
    def __init__(self):
        """Inicializa el juego y todos sus componentes."""
        # Configurar pantalla
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("PONG - Proyecto Final")
        self.clock = pygame.time.Clock()
        
        # Fuentes
        self.font_large = pygame.font.Font(None, 74)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        
        # Crear objetos del juego
        self.paddle1 = Paddle(PADDLE_MARGIN, SCREEN_HEIGHT // 2 - PADDLE_HEIGHT // 2, BLUE)
        self.paddle2 = Paddle(
            SCREEN_WIDTH - PADDLE_MARGIN - PADDLE_WIDTH,
            SCREEN_HEIGHT // 2 - PADDLE_HEIGHT // 2,
            RED
        )
        self.ball = Ball()
        
        # IA
        self.ai = AI(self.paddle2)
        self.ai_enabled = False
        
        # Estado inicial
        self.state = self.STATE_MENU
        self.winner = None
        self.running = True
    
    def handle_events(self):
        """
        Procesa todos los eventos de entrada (teclado, ventana).
        
        Eventos manejados:
            - QUIT: Cerrar ventana
            - KEYDOWN: Teclas presionadas (controles del juego)
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                # Tecla ESC: Salir
                if event.key == pygame.K_ESCAPE:
                    if self.state == self.STATE_MENU:
                        self.running = False
                    else:
                        self.state = self.STATE_MENU
                
                # Tecla ESPACIO: Iniciar/Pausar
                if event.key == pygame.K_SPACE:
                    if self.state == self.STATE_MENU:
                        self.start_game()
                    elif self.state == self.STATE_PLAYING:
                        self.state = self.STATE_PAUSED
                    elif self.state == self.STATE_PAUSED:
                        self.state = self.STATE_PLAYING
                    elif self.state == self.STATE_GAME_OVER:
                        self.state = self.STATE_MENU
                
                # Tecla R: Reiniciar
                if event.key == pygame.K_r:
                    self.start_game()
                
                # Tecla M: Activar/Desactivar IA
                if event.key == pygame.K_m:
                    self.ai_enabled = not self.ai_enabled
    
    def handle_input(self):
        """
        Procesa la entrada continua del teclado para el movimiento de paletas.
        
        Controles:
            - W/S: Jugador 1 (izquierda)
            - Flechas Arriba/Abajo: Jugador 2 (derecha, si IA está desactivada)
        """
        if self.state != self.STATE_PLAYING:
            return
        
        keys = pygame.key.get_pressed()
        
        # Jugador 1 (izquierda)
        if keys[pygame.K_w]:
            self.paddle1.move_up()
        if keys[pygame.K_s]:
            self.paddle1.move_down()
        
        # Jugador 2 (derecha) - Solo si IA está desactivada
        if not self.ai_enabled:
            if keys[pygame.K_UP]:
                self.paddle2.move_up()
            if keys[pygame.K_DOWN]:
                self.paddle2.move_down()
    
    def start_game(self):
        """Inicia o reinicia una nueva partida."""
        self.paddle1.score = 0
        self.paddle2.score = 0
        self.paddle1.reset_position()
        self.paddle2.reset_position()
        self.ball.reset()
        self.winner = None
        self.state = self.STATE_PLAYING
    
    def update(self):
        """
        Actualiza la lógica del juego cada frame.
        
        Incluye:
            - Movimiento de la pelota
            - Colisiones con paletas
            - Verificación de puntos
            - Control de la IA
            - Verificación de victoria
        """
        if self.state != self.STATE_PLAYING:
            return
        
        # Mover pelota
        self.ball.move()
        
        # Verificar colisiones con paletas
        self.ball.check_paddle_collision(self.paddle1)
        self.ball.check_paddle_collision(self.paddle2)
        
        # Verificar si se anotó punto
        scorer = self.ball.check_score()
        if scorer == 1:
            self.paddle1.score += 1
            self.ball.reset()
        elif scorer == 2:
            self.paddle2.score += 1
            self.ball.reset()
        
        # Actualizar IA si está activada
        if self.ai_enabled:
            self.ai.update(self.ball)
        
        # Verificar victoria
        if self.paddle1.score >= WINNING_SCORE:
            self.winner = "Jugador 1"
            self.state = self.STATE_GAME_OVER
        elif self.paddle2.score >= WINNING_SCORE:
            self.winner = "Jugador 2" if not self.ai_enabled else "IA"
            self.state = self.STATE_GAME_OVER
    
    def draw_center_line(self):
        """Dibuja la línea central punteada."""
        line_height = 20
        gap = 10
        x = SCREEN_WIDTH // 2
        
        for y in range(0, SCREEN_HEIGHT, line_height + gap):
            pygame.draw.rect(screen, DARK_GRAY, (x - 2, y, 4, line_height))
    
    def draw_scores(self):
        """Dibuja los marcadores de ambos jugadores."""
        # Puntuación Jugador 1
        score1_text = self.font_large.render(str(self.paddle1.score), True, BLUE)
        self.screen.blit(score1_text, (SCREEN_WIDTH // 4 - score1_text.get_width() // 2, 30))
        
        # Puntuación Jugador 2
        score2_text = self.font_large.render(str(self.paddle2.score), True, RED)
        self.screen.blit(score2_text, (3 * SCREEN_WIDTH // 4 - score2_text.get_width() // 2, 30))
    
    def draw_menu(self):
        """Dibuja la pantalla del menú principal."""
        # Título
        #title = self.font_large.render("Proyecto Final de Sexto Semestre", True, WHITE)
        #self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 150))
        
        # Subtítulo
        subtitle = self.font_small.render("PONG", True, GRAY)
        self.screen.blit(subtitle, (SCREEN_WIDTH // 2 - subtitle.get_width() // 2, 220))
        
        # Instrucciones
        instructions = [
            "ESPACIO - Iniciar juego",
            "W/S - Mover Jugador 1",
            "Flechas - Mover Jugador 2",
            f"(M) - IA: {'Activada' if self.ai_enabled else 'Desactivada'}",
            "ESC - Salir"
        ]
        
        y_offset = 320
        for instruction in instructions:
            text = self.font_small.render(instruction, True, GRAY)
            self.screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, y_offset))
            y_offset += 40
    
    def draw_paused(self):
        """Dibuja la pantalla de pausa sobre el juego."""
        # Fondo semitransparente
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Texto de pausa
        pause_text = self.font_large.render("PAUSA", True, WHITE)
        self.screen.blit(pause_text, (SCREEN_WIDTH // 2 - pause_text.get_width() // 2, 250))
        
        continue_text = self.font_small.render("ESPACIO para continuar", True, GRAY)
        self.screen.blit(continue_text, (SCREEN_WIDTH // 2 - continue_text.get_width() // 2, 330))
    
    def draw_game_over(self):
        """Dibuja la pantalla de fin de juego."""
        # Fondo semitransparente
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Texto de victoria
        winner_color = BLUE if self.winner == "Jugador 1" else RED
        winner_text = self.font_large.render(f"{self.winner} Gana!", True, winner_color)
        self.screen.blit(winner_text, (SCREEN_WIDTH // 2 - winner_text.get_width() // 2, 250))
        
        # Instrucciones
        continue_text = self.font_small.render("ESPACIO para volver al menu", True, GRAY)
        self.screen.blit(continue_text, (SCREEN_WIDTH // 2 - continue_text.get_width() // 2, 330))
        
        restart_text = self.font_small.render("R para reiniciar", True, GRAY)
        self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 370))
    
    def draw(self):
        """
        Renderiza todos los elementos visuales del juego.
        
        El renderizado depende del estado actual del juego.
        """
        # Limpiar pantalla
        self.screen.fill(BLACK)
        
        if self.state == self.STATE_MENU:
            self.draw_menu()
        else:
            # Dibujar elementos del juego
            self.draw_center_line()
            self.paddle1.draw(self.screen)
            self.paddle2.draw(self.screen)
            self.ball.draw(self.screen)
            self.draw_scores()
            
            # Indicador de IA
            if self.ai_enabled:
                ai_text = self.font_small.render("IA", True, GREEN)
                self.screen.blit(ai_text, (SCREEN_WIDTH - 50, SCREEN_HEIGHT - 40))
            
            # Overlays según estado
            if self.state == self.STATE_PAUSED:
                self.draw_paused()
            elif self.state == self.STATE_GAME_OVER:
                self.draw_game_over()
        
        pygame.display.flip()
    
    def run(self):
        """
        Ejecuta el ciclo principal del juego.
        
        El ciclo se ejecuta a 60 FPS y maneja:
            1. Procesamiento de eventos
            2. Entrada del usuario
            3. Actualización de lógica
            4. Renderizado
        """
        while self.running:
            self.handle_events()
            self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

# =============================================================================
# PUNTO DE ENTRADA
# =============================================================================
if __name__ == "__main__":
    print("=" * 50)
    print("PONG - Proyecto Final de Semestre")
    print("=" * 50)
    print("\nIniciando juego...")
    print("\nControles:")
    print("  Jugador 1: W (arriba), S (abajo)")
    print("  Jugador 2: Flecha Arriba, Flecha Abajo")
    print("  ESPACIO: Iniciar/Pausar")
    print("  M: Activar/Desactivar IA")
    print("  R: Reiniciar")
    print("  ESC: Salir/Menu")
    print("\n")
    
    # Crear variable global screen para draw_center_line
    screen = None
    
    game = Game()
    screen = game.screen  # Asignar referencia global
    game.run()
