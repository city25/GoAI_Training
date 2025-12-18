#!/usr/bin/env python3
"""围棋人机对战 - Pygame 版本（保留命令行难度选择）"""
import os
import sys
import math
import pygame
from typing import Optional, Tuple

# 添加路径以导入 go_core
_this_dir = os.path.dirname(os.path.abspath(__file__))
_parent_dir = os.path.abspath(os.path.join(_this_dir, ".."))
sys.path.insert(0, _parent_dir)

from go_core import GoGame, GoAI

BOARD_SIZE = 19
MARGIN = 36
CELL = 36
WIN_SIZE = MARGIN * 2 + CELL * (BOARD_SIZE - 1)

BLACK = (20, 20, 20)
WHITE = (230, 230, 230)
BG = (245, 200, 120)
LINE_COLOR = (60, 40, 20)

def idx_to_letter(col: int) -> str:
    # 列索引到字母，跳过 I
    base = ord('A') + col
    if col >= 8:
        base += 1
    return chr(base)

def draw_board(surface, game: GoGame, font):
    surface.fill(BG)
    # 画坐标字母
    for j in range(BOARD_SIZE):
        letter = idx_to_letter(j)
        text = font.render(letter, True, LINE_COLOR)
        x = MARGIN + j * CELL
        surface.blit(text, (x - text.get_width() // 2, 4))

    for i in range(BOARD_SIZE):
        num = str(i + 1)
        text = font.render(num, True, LINE_COLOR)
        y = MARGIN + i * CELL
        surface.blit(text, (4, y - text.get_height() // 2))

    # 网格线
    for i in range(BOARD_SIZE):
        start = (MARGIN, MARGIN + i * CELL)
        end = (MARGIN + (BOARD_SIZE - 1) * CELL, MARGIN + i * CELL)
        pygame.draw.line(surface, LINE_COLOR, start, end, 1)
    for j in range(BOARD_SIZE):
        start = (MARGIN + j * CELL, MARGIN)
        end = (MARGIN + j * CELL, MARGIN + (BOARD_SIZE - 1) * CELL)
        pygame.draw.line(surface, LINE_COLOR, start, end, 1)

    # 棋子
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            v = game.board[r, c]
            if v == 0:
                continue
            x = MARGIN + c * CELL
            y = MARGIN + r * CELL
            color = BLACK if v == 1 else WHITE
            pygame.draw.circle(surface, color, (x, y), CELL // 2 - 2)
            if v == -1:
                pygame.draw.circle(surface, LINE_COLOR, (x, y), 3)

def pos_to_move(pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
    x, y = pos
    # 计算最接近的格点
    fx = (x - MARGIN) / CELL
    fy = (y - MARGIN) / CELL
    col = int(round(fx))
    row = int(round(fy))
    if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
        # 检查点击是否足够靠近交点
        cx = MARGIN + col * CELL
        cy = MARGIN + row * CELL
        if math.hypot(cx - x, cy - y) <= CELL * 0.6:
            return (row, col)
    return None

def main():
    print("=" * 60)
    print("围棋 - 人机对战（Pygame 界面，命令行选择难度）")
    print("=" * 60)

    try:
        depth = int(input("请输入AI难度（1-3，推荐2）: "))
        depth = max(1, min(3, depth))
    except Exception:
        depth = 2

    game = GoGame()
    ai = GoAI(-1, search_depth=depth)

    pygame.init()
    screen = pygame.display.set_mode((WIN_SIZE, WIN_SIZE))
    pygame.display.set_caption("围棋 人机 - 黑先（按 P 键 pass）")
    font = pygame.font.SysFont(None, 18)
    clock = pygame.time.Clock()

    running = True
    move_count = 0

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game.current_player == 1:
                    mv = pos_to_move(event.pos)
                    if mv is None:
                        print("点击不在交点附近，忽略。")
                    else:
                        if game.is_valid_move(mv):
                            game.make_move(mv)
                            move_count += 1
                        else:
                            print("非法落子！")
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    if game.current_player == 1:
                        game.pass_move()
                        print("玩家选择 pass")

        # AI 回合
        if not game.game_over and game.current_player == -1:
            print("AI 思考中...")
            ai_move = ai.get_best_move(game)
            if ai_move:
                game.make_move(ai_move)
                move_count += 1
                coord = f"{idx_to_letter(ai_move[1])}{ai_move[0] + 1}"
                print(f"AI落子: {coord}")
            else:
                game.pass_move()
                print("AI 选择 pass")

        draw_board(screen, game, font)

        pygame.display.flip()

        if game.game_over or move_count >= 400:
            running = False

        clock.tick(30)

    # 显示结局信息并等待退出
    print("对局结束。")
    if game.winner == 1:
        print("黑棋胜！")
    elif game.winner == -1:
        print("白棋胜！")
    else:
        print("平局或未分胜负。")

    # 在窗口停留，直到关闭
    stay = True
    while stay:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                stay = False
        clock.tick(10)
    pygame.quit()

if __name__ == "__main__":
    main()