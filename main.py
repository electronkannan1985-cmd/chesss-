import pygame
import chess.png
import chess
import io
import time

# 1. Setup Data
user_name = input("Enter your name: ")

p1 = """[FEN "r6k/p5pp/8/4N3/8/1Q6/B7/4K3 w - - 0 1"]
1. Qg8+ Rxg8 2. Nf7# 1-0"""

p2 = """[FEN "2Q2K2/8/8/6n1/8/8/6p1/3r2k1 b - - 0 1"]
1... Rd8+ 2. Qxd8 Ne6+ 3. Kf7 Nxd8+ *"""

p3 = """[FEN "4k3/5R2/7R/8/q7/2K5/8/8 w - - 0 1"]
1. Ra7 Qxa7 2. Rh8+ Ke7 3. Rh7+ Kf6 4. Rxa7 *"""

puzzles = [p1, p2, p3]

def parse_puzzle(text):
    game = chess.pgn.read_game(io.StringIO(text))
    return game.board(), list(game.mainline_moves())

boards = []
move_sequences = []
for p in puzzles:
    b, m = parse_puzzle(p)
    boards.append(b)
    move_sequences.append(m)

# Pygame Setup
WIDTH, HEIGHT = 560, 650
SQ_SIZE = 560 // 8
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
font_ui = pygame.font.SysFont("Arial", 24, bold=True)
font_msg = pygame.font.SysFont("Verdana", 50, bold=True)

def draw_board(screen, board):
    colors = [(240, 217, 181), (181, 136, 99)]
    for r in range(8):
        for c in range(8):
            pygame.draw.rect(screen, colors[(r + c) % 2], (c*SQ_SIZE, r*SQ_SIZE, SQ_SIZE, SQ_SIZE))
    
    p_font = pygame.font.SysFont("Segoe UI Symbol", 45)
    symbols = {'R':'♖','N':'♘','B':'♗','Q':'♕','K':'♔','P':'♙','r':'♜','n':'♞','b':'♝','q':'♛','k':'♚','p':'♟'}
    for sq in chess.SQUARES:
        p = board.piece_at(sq)
        if p:
            img = p_font.render(symbols[p.symbol()], True, (0,0,0))
            screen.blit(img, (chess.square_file(sq)*SQ_SIZE+8, (7-chess.square_rank(sq))*SQ_SIZE-5))

def show_status(text, color):
    overlay = font_msg.render(text, True, color)
    rect = overlay.get_rect(center=(WIDTH//2, HEIGHT//2))
    # Draw a small shadow box for readability
    pygame.draw.rect(screen, (0,0,0), (rect.x-10, rect.y-10, rect.width+20, rect.height+20))
    screen.blit(overlay, rect)
    pygame.display.flip()
    time.sleep(1.2)

# State
curr_idx = 0
selected_sq = None
results = []
running = True

# --- MAIN GAME LOOP ---
while running and curr_idx < len(puzzles):
    screen.fill((30, 30, 30))
    board = boards[curr_idx]
    moves = move_sequences[curr_idx]
    
    draw_board(screen, board)
    info = font_ui.render(f"Puzzle {curr_idx+1}/3 | Player: {user_name}", True, (255,255,255))
    screen.blit(info, (20, 580))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            c, r = event.pos[0]//SQ_SIZE, 7-(event.pos[1]//SQ_SIZE)
            selected_sq = chess.square(c, r)

        if event.type == pygame.MOUSEBUTTONUP and selected_sq is not None:
            c, r = event.pos[0]//SQ_SIZE, 7-(event.pos[1]//SQ_SIZE)
            target_sq = chess.square(c, r)
            user_move = chess.Move(selected_sq, target_sq)

            if moves and user_move == moves[0]:
                board.push(moves.pop(0))
                if moves: # Opponent's auto-response
                    draw_board(screen, board)
                    pygame.display.flip()
                    time.sleep(0.5)
                    board.push(moves.pop(0))
                
                if not moves:
                    show_status("CORRECT!", (0, 255, 0))
                    results.append(f"Puzzle {curr_idx+1}: SUCCESS ✅")
                    curr_idx += 1
            else:
                show_status("WRONG!", (255, 0, 0))
                results.append(f"Puzzle {curr_idx+1}: WRONG ❌")
                curr_idx += 1
            
            selected_sq = None

    pygame.display.flip()

# --- THE FINAL RESULT SCREEN ---
if running:
    screen.fill((20, 20, 20))
    title = font_msg.render("FINAL RESULTS", True, (255, 215, 0))
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 50))
    
    for i, res in enumerate(results):
        color = (0, 255, 0) if "SUCCESS" in res else (255, 0, 0)
        res_text = font_ui.render(res, True, color)
        screen.blit(res_text, (WIDTH//2 - res_text.get_width()//2, 150 + (i * 50)))
    
    exit_msg = font_ui.render("Close window to exit.", True, (200, 200, 200))
    screen.blit(exit_msg, (WIDTH//2 - exit_msg.get_width()//2, 500))
    pygame.display.flip()
    
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                waiting = False

pygame.quit()

# --- FINAL PRINT IN TERMINAL ---
print("\n" + "="*40)
print(f" FINAL PERFORMANCE REPORT: {user_name.upper()} ")
print("="*40)
for r in results:
    print(r)
print("="*40)
print(user_name)
print("Game Finished. Great job!")
