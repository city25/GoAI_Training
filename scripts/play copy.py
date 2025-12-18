#!/usr/bin/env python3
# play.py - 围棋人对战程序（高容错点击版）

import os, sys, pygame, time
from typing import Tuple, Dict, List, Optional

# 确保脚本目录与父目录被加入模块搜索路径
_this_dir = os.path.dirname(os.path.abspath(__file__))
_parent_dir = os.path.abspath(os.path.join(_this_dir, ".."))
if _this_dir not in sys.path:
    sys.path.insert(0, _this_dir)
if _parent_dir not in sys.path:
    sys.path.insert(0, _parent_dir)

# 现在安全导入
from chess_core import GoGame, GoAI  # 假设我们有一个围棋的类

class GoGUI:
    """围棋图形界面 - 高容错点击版"""
    
    def __init__(self, ai_depth: int = 3):
        pygame.init()
        self.width, self.height = 1080, 1080
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("围棋 - 人机对战（高容错版）")
        
        self.go_game = GoGame()
        self.ai = GoAI(search_depth=ai_depth)
        
        self.cell_size = 54
        self.board_margin_x = 18
        self.board_margin_y = 18
        
        self.selected_position = None
        self.valid_moves = []
        
        # 颜色定义
        self.bg_color = (240, 240, 240)
        self.board_color = (0, 100, 0)
        self.line_color = (0, 0, 0)
        self.white_color = (255, 255, 255)
        self.black_color = (0, 0, 0)
        self.hint_color = (0, 255, 0)
        self.hover_color = (255, 255, 0, 100)  # 悬停提示
        
        self.font = pygame.font.SysFont('simhei', 24)
        self.small_font = pygame.font.SysFont('simhei', 18)
        
        self.game_mode = 'human_vs_ai'
        self.ai_thinking = False
    
    def draw_board(self, screen):
        """绘制棋盘"""
        screen.fill(self.bg_color)
        
        # 绘制棋盘背景
        board_rect = pygame.Rect(
            self.board_margin_x - 10,
            self.board_margin_y - 10,
            19 * self.cell_size + 20,
            19 * self.cell_size + 20
        )
        pygame.draw.rect(screen, self.board_color, board_rect)
        
        # 绘制横线
        for i in range(19):
            y = self.board_margin_y + i * self.cell_size
            pygame.draw.line(
                screen, self.line_color,
                (self.board_margin_x, y),
                (self.board_margin_x + 19 * self.cell_size, y),
                2
            )
        
        # 绘制竖线
        for i in range(19):
            x = self.board_margin_x + i * self.cell_size
            pygame.draw.line(
                screen, self.line_color,
                (x, self.board_margin_y),
                (x, self.board_margin_y + 19 * self.cell_size),
                2
            )
    
    def draw_stones(self, screen):
        """绘制棋子"""
        for i in range(19):
            for j in range(19):
                stone = self.go_game.board[i, j]
                if stone != 0:
                    x = self.board_margin_x + j * self.cell_size
                    y = self.board_margin_y + i * self.cell_size
                    
                    # 绘制棋子圆形背景
                    color = self.white_color if stone == 1 else self.black_color
                    pygame.draw.circle(screen, color, (x, y), 27)
    
    def draw_valid_moves(self, screen):
        """绘制合法走法提示"""
        for move in self.valid_moves:
            x, y = move
            target_x = self.board_margin_x + y * self.cell_size
            target_y = self.board_margin_y + x * self.cell_size
            pygame.draw.circle(screen, self.hint_color, (target_x, target_y), 10)
    
    def draw_info(self, screen):
        """绘制游戏信息"""
        # 当前玩家信息
        player_text = f"当前回合: {'白方（你）' if self.go_game.current_player == 1 else '黑方（AI）'}"
        text_surface = self.small_font.render(player_text, True, self.line_color)
        screen.blit(text_surface, (20, 20))
        
        # 游戏状态信息
        if self.go_game.game_over:
            status_text = f"游戏结束! 胜利方: {self.go_game.winner}"
            color = self.white_color if self.go_game.winner == 1 else self.black_color
            status_surface = self.small_font.render(status_text, True, color)
            screen.blit(status_surface, (20, 50))
        
        # 操作提示
        hint_text = "点击空位下棋，绿色提示为可落子位置"
        hint_surface = self.small_font.render(hint_text, True, self.line_color)
        screen.blit(hint_surface, (20, 80))
        
        # AI难度
        ai_text = f"AI搜索深度: {self.ai.search_depth}"
        ai_surface = self.small_font.render(ai_text, True, self.line_color)
        screen.blit(ai_surface, (20, 110))
        
        # AI思考状态
        if self.ai_thinking:
            think_text = "AI正在思考中..."
            think_surface = self.small_font.render(think_text, True, (150, 0, 0))
            screen.blit(think_surface, (20, 140))
    
    def get_board_position(self, mouse_pos: Tuple) -> Optional[Tuple]:
        """将鼠标位置转换为棋盘坐标 - 高容错版"""
        x, y = mouse_pos
        
        # 使用 round() 四舍五入，允许点击格子任何位置
        board_x = round((x - self.board_margin_x) / self.cell_size)
        board_y = round((y - self.board_margin_y) / self.cell_size)
        
        if 0 <= board_x < 19 and 0 <= board_y < 19:
            return (board_y, board_x)
        return None
    
    def handle_player_move(self, pos: Tuple):
        """处理玩家走棋 - 高容错版"""
        r, c = pos
        
        # 选择落子位置
        if self.go_game.current_player == 1:
            if self.go_game.board[r, c] == 0:
                self.go_game.make_move(r, c)
                print(f"你的走法: {(r, c)}")
    
    def handle_ai_turn(self):
        """处理AI回合"""
        if not self.go_game.game_over and self.go_game.current_player == -1 and not self.ai_thinking:
            self.ai_thinking = True
            print("AI正在思考...")
            
            ai_move = self.ai.get_best_move(self.go_game)
            
            if ai_move:
                self.go_game.make_move(*ai_move)
                print(f"AI走法: {ai_move}")
            
            self.ai_thinking = False
    
    def run(self):
        """运行游戏主循环"""
        clock = pygame.time.Clock()
        running = True
        print("游戏开始！你是白方，先手。")
        print("优化：点击容错增强，支持附近棋子智能选择")
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and not self.ai_thinking:
                    if event.button == 1:  # 左键
                        pos = self.get_board_position(event.pos)
                        if pos:
                            self.handle_player_move(pos)
            
            # AI回合
            self.handle_ai_turn()
            
            # 绘制
            self.draw_board(self.screen)
            self.draw_stones(self.screen)
            self.draw_valid_moves(self.screen)
            self.draw_info(self.screen)
            
            pygame.display.flip()
            clock.tick(60)
        
        pygame.quit()
        print("游戏结束！")

def main():
    """主函数：启动人对战"""
    print("="*60)
    print("围棋 - 人机对战（高容错点击版）")
    print("="*60)
    print("优化特性：点击容错增强，支持附近棋子智能选择")
    
    try:
        depth = int(input("请输入AI难度（1-5，推荐3）: "))
        depth = max(1, min(5, depth))
    except:
        depth = 3
    
    gui = GoGUI(ai_depth=depth)
    gui.run()

if __name__ == "__main__":
    main()
