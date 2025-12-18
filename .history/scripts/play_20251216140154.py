# #!/usr/bin/env python3
# # play.py - 人对战程序（带图形界面）
# import os, sys, pygame
# from typing import Tuple

# # 确保脚本目录与父目录被加入模块搜索路径（按需启用）
# _this_dir = os.path.dirname(os.path.abspath(__file__))
# _parent_dir = os.path.abspath(os.path.join(_this_dir, ".."))
# if _this_dir not in sys.path:
#     sys.path.insert(0, _this_dir)
# if _parent_dir not in sys.path:
#     sys.path.insert(0, _parent_dir)

# # 现在安全导入
# from chess_core import ChineseChess, ChessAI



# class ChessGUI:
#     """中国象棋图形界面"""
    
#     def __init__(self, ai_depth: int = 3):
#         pygame.init()
#         self.width, self.height = 720, 800
#         self.screen = pygame.display.set_mode((self.width, self.height))
#         pygame.display.set_caption("中国象棋 - 人机对战")
        
#         self.chess_game = ChineseChess()
#         self.ai = ChessAI('black', search_depth=ai_depth)  # AI执黑方
        
#         self.cell_size = 70
#         self.board_margin_x = (self.width - 8 * self.cell_size) // 2
#         self.board_margin_y = (self.height - 9 * self.cell_size) // 2
        
#         self.selected_piece = None
#         self.valid_moves = []
        
#         # 颜色定义
#         self.bg_color = (240, 217, 181)
#         self.board_color = (210, 180, 140)
#         self.line_color = (0, 0, 0)
#         self.red_color = (255, 0, 0)
#         self.black_color = (0, 0, 0)
#         self.hint_color = (0, 255, 0)
        
#         self.font = pygame.font.SysFont('simhei', 24)
#         self.small_font = pygame.font.SysFont('simhei', 18)
        
#         self.game_mode = 'human_vs_ai'  # 人对AI模式
    
#     def draw_board(self):
#         """绘制棋盘"""
#         self.screen.fill(self.bg_color)
        
#         # 绘制棋盘背景
#         board_rect = pygame.Rect(
#             self.board_margin_x - 10,
#             self.board_margin_y - 10,
#             8 * self.cell_size + 20,
#             9 * self.cell_size + 20
#         )
#         pygame.draw.rect(self.screen, self.board_color, board_rect)
        
#         # 绘制横线
#         for i in range(10):
#             y = self.board_margin_y + i * self.cell_size
#             pygame.draw.line(
#                 self.screen, self.line_color,
#                 (self.board_margin_x, y),
#                 (self.board_margin_x + 8 * self.cell_size, y),
#                 2
#             )
        
#         # 绘制竖线
#         for i in range(9):
#             x = self.board_margin_x + i * self.cell_size
#             if i == 0 or i == 8:
#                 pygame.draw.line(
#                     self.screen, self.line_color,
#                     (x, self.board_margin_y),
#                     (x, self.board_margin_y + 9 * self.cell_size),
#                     2
#                 )
#             else:
#                 pygame.draw.line(
#                     self.screen, self.line_color,
#                     (x, self.board_margin_y),
#                     (x, self.board_margin_y + 4 * self.cell_size),
#                     2
#                 )
#                 pygame.draw.line(
#                     self.screen, self.line_color,
#                     (x, self.board_margin_y + 5 * self.cell_size),
#                     (x, self.board_margin_y + 9 * self.cell_size),
#                     2
#                 )
        
#         # 绘制九宫斜线
#         # 红方九宫
#         pygame.draw.line(
#             self.screen, self.line_color,
#             (self.board_margin_x + 3 * self.cell_size, self.board_margin_y + 7 * self.cell_size),
#             (self.board_margin_x + 5 * self.cell_size, self.board_margin_y + 9 * self.cell_size),
#             2
#         )
#         pygame.draw.line(
#             self.screen, self.line_color,
#             (self.board_margin_x + 5 * self.cell_size, self.board_margin_y + 7 * self.cell_size),
#             (self.board_margin_x + 3 * self.cell_size, self.board_margin_y + 9 * self.cell_size),
#             2
#         )
        
#         # 黑方九宫
#         pygame.draw.line(
#             self.screen, self.line_color,
#             (self.board_margin_x + 3 * self.cell_size, self.board_margin_y),
#             (self.board_margin_x + 5 * self.cell_size, self.board_margin_y + 2 * self.cell_size),
#             2
#         )
#         pygame.draw.line(
#             self.screen, self.line_color,
#             (self.board_margin_x + 5 * self.cell_size, self.board_margin_y),
#             (self.board_margin_x + 3 * self.cell_size, self.board_margin_y + 2 * self.cell_size),
#             2
#         )
    
#     def draw_pieces(self):
#         """绘制棋子"""
#         piece_names = {
#             1: '帅', -1: '将',
#             2: '仕', -2: '士', 
#             3: '相', -3: '象',
#             4: '马', -4: '马',
#             5: '车', -5: '车',
#             6: '炮', -6: '炮',
#             7: '兵', -7: '卒'
#         }
        
#         for i in range(10):
#             for j in range(9):
#                 piece = self.chess_game.board[i, j]
#                 if piece != 0:
#                     x = self.board_margin_x + j * self.cell_size
#                     y = self.board_margin_y + i * self.cell_size
                    
#                     # 绘制棋子圆形背景
#                     color = self.red_color if piece > 0 else self.black_color
#                     pygame.draw.circle(self.screen, (255, 255, 255), (x, y), 30)
#                     pygame.draw.circle(self.screen, color, (x, y), 30, 2)
                    
#                     # 绘制棋子文字
#                     text = self.font.render(piece_names[piece], True, color)
#                     text_rect = text.get_rect(center=(x, y))
#                     self.screen.blit(text, text_rect)
    
#     def draw_valid_moves(self):
#         """绘制合法走法提示"""
#         for move in self.valid_moves:
#             x1, y1, x2, y2 = move
#             if (x1, y1) == self.selected_piece:
#                 target_x = self.board_margin_x + y2 * self.cell_size
#                 target_y = self.board_margin_y + x2 * self.cell_size
#                 pygame.draw.circle(self.screen, self.hint_color, (target_x, target_y), 10)
    
#     def draw_info(self):
#         """绘制游戏信息"""
#         # 当前玩家信息
#         player_text = f"当前回合: {'红方（你）' if self.chess_game.current_player == 'red' else '黑方（AI）'}"
#         text_surface = self.small_font.render(player_text, True, self.line_color)
#         self.screen.blit(text_surface, (20, 20))
        
#         # 游戏状态信息
#         if self.chess_game.game_over:
#             status_text = f"游戏结束! 胜利方: {self.chess_game.winner}"
#             color = self.red_color if self.chess_game.winner == 'red' else self.black_color
#             status_surface = self.small_font.render(status_text, True, color)
#             self.screen.blit(status_surface, (20, 50))
        
#         # 操作提示
#         hint_text = "点击红方棋子选择，再点击绿色提示落子"
#         hint_surface = self.small_font.render(hint_text, True, self.line_color)
#         self.screen.blit(hint_surface, (20, 80))
        
#         # AI难度
#         ai_text = f"AI搜索深度: {self.ai.search_depth}"
#         ai_surface = self.small_font.render(ai_text, True, self.line_color)
#         self.screen.blit(ai_surface, (20, 110))
    
#     def get_board_position(self, mouse_pos: Tuple) -> Tuple:
#         """将鼠标位置转换为棋盘坐标"""
#         x, y = mouse_pos
#         board_x = (x - self.board_margin_x) // self.cell_size
#         board_y = (y - self.board_margin_y) // self.cell_size
        
#         if 0 <= board_x < 9 and 0 <= board_y < 10:
#             return (board_y, board_x)
#         return None
    
#     def run(self):
#         """运行游戏主循环"""
#         clock = pygame.time.Clock()
#         running = True
        
#         print("游戏开始！你是红方，先手。")
        
#         while running:
#             for event in pygame.event.get():
#                 if event.type == pygame.QUIT:
#                     running = False
                
#                 elif event.type == pygame.MOUSEBUTTONDOWN:
#                     if not self.chess_game.game_over:
#                         pos = self.get_board_position(event.pos)
#                         if pos:
#                             r, c = pos
                            
#                             # 红方回合（玩家）
#                             if self.chess_game.current_player == 'red':
#                                 if self.selected_piece is None:
#                                     # 选择棋子
#                                     if self.chess_game.board[r, c] > 0:
#                                         self.selected_piece = (r, c)
#                                         self.valid_moves = self.chess_game.get_legal_moves('red')
#                                         self.valid_moves = [m for m in self.valid_moves if m[0] == r and m[1] == c]
#                                 else:
#                                     # 落子
#                                     for move in self.valid_moves:
#                                         if move[2] == r and move[3] == c:
#                                             self.chess_game.make_move(move)
#                                             print(f"你的走法: {move}")
#                                             self.selected_piece = None
#                                             self.valid_moves = []
#                                             break
#                                     else:
#                                         # 点击无效位置，清空选择
#                                         self.selected_piece = None
#                                         self.valid_moves = []
            
#             # AI回合（黑方）
#             if not self.chess_game.game_over and self.chess_game.current_player == 'black':
#                 ai_move = self.ai.get_best_move(self.chess_game)
#                 if ai_move:
#                     self.chess_game.make_move(ai_move)
#                     print(f"AI走法: {ai_move}")
            
#             # 绘制界面
#             self.draw_board()
#             self.draw_pieces()
#             self.draw_valid_moves()
#             self.draw_info()
            
#             pygame.display.flip()
#             clock.tick(30)
        
#         pygame.quit()
#         print("游戏结束！")

# def main():
#     """主函数：启动人对战"""
#     print("="*60)
#     print("中国象棋 - 人机对战")
#     print("="*60)
#     print("你是红方，先手。点击棋子选择，绿色提示为可落子位置。")
    
#     # 设置AI难度（搜索深度）
#     try:
#         depth = int(input("请输入AI难度（1-5，推荐3）: "))
#         depth = max(1, min(5, depth))
#     except:
#         depth = 3
    
#     # 启动游戏
#     gui = ChessGUI(ai_depth=depth)
#     gui.run()

# if __name__ == "__main__":
#     main()


#!/usr/bin/env python3
"""后台训练脚本 - 完整修复版"""
import sys
import os
import json
import time
import argparse
from datetime import datetime
from typing import Optional, List, Dict, Any

# 添加路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from chess_core import ChineseChess, ChessAI
from chess_core.utils import get_cpu_usage, get_memory_usage, format_time

class SelfPlayTrainer:
    """自我对弈训练系统（修复胜负判定）"""
    
    def __init__(self, ai1: ChessAI, ai2: ChessAI, output_dir: str = "train_data"):
        self.ai1 = ai1
        self.ai2 = ai2
        
        # 创建训练数据目录
        self.output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), output_dir)
        os.makedirs(self.output_dir, exist_ok=True)
        print(f"训练数据将保存到: {self.output_dir}")
        
        # 批次管理
        self.current_batch: Dict[str, List] = {}
        self.batch_start_game = 1
        
        # 批次统计
        self.batch_stats = {
            'total_games': 0,
            'red_wins': 0,
            'black_wins': 0,
            'draws': 0,
            'total_moves': 0,
        }
        
        # 全局统计
        self.global_stats = {
            'total_games': 0,
            'total_batches': 0,
            'start_time': time.time(),
        }
        
    def run_self_play(self, max_games: int = 1000000):
        """运行自我对弈训练"""
        print("="*80)
        print("中国象棋AI自我对弈训练系统（修复版）")
        print("="*80)
        print(f"AI搜索深度: {self.ai1.search_depth}")
        print(f"总训练局数: {max_games:,}")
        print(f"每批次局数: 1,000")
        print(f"保存目录: {self.output_dir}")
        print("="*80)
        
        try:
            for game_id in range(1, max_games + 1):
                # 运行单局对弈
                game_start = time.time()
                game_states = self._play_single_game(game_id)
                game_duration = time.time() - game_start
                
                # 记录到当前批次
                batch_key = f'train_{game_id}'
                self.current_batch[batch_key] = game_states
                
                # 更新统计
                self.batch_stats['total_games'] += 1
                self.batch_stats['total_moves'] += len(game_states)
                self.global_stats['total_games'] += 1
                
                # 记录胜负
                result = game_states[-1]['result'] if game_states else 'draw'
                if result == 'red':
                    self.batch_stats['red_wins'] += 1
                elif result == 'black':
                    self.batch_stats['black_wins'] += 1
                else:
                    self.batch_stats['draws'] += 1
                
                # 每1000局保存一个批次
                if game_id % 1000 == 0:
                    self._save_batch(game_id)
                    self._print_batch_progress(game_id, game_duration)
                    
                    # 重置批次数据
                    self.current_batch = {}
                    self.batch_start_game = game_id + 1
                    self.batch_stats = {
                        'total_games': 0,
                        'red_wins': 0,
                        'black_wins': 0,
                        'draws': 0,
                        'total_moves': 0,
                    }
                
                # 休眠释放CPU
                time.sleep(0.005)
                
        except KeyboardInterrupt:
            print("\n\n检测到 Ctrl+C，正在保存数据...")
            if self.current_batch:
                self._save_batch(game_id)
        
        except Exception as e:
            print(f"\n\n发生错误: {e}")
            import traceback
            traceback.print_exc()
            if self.current_batch:
                self._save_batch(game_id)
        
        finally:
            self.global_stats['end_time'] = time.time()
            self.global_stats['total_time'] = self.global_stats['end_time'] - self.global_stats['start_time']
            self._print_final_stats()
        
    def _play_single_game(self, game_id: int) -> List[Dict[str, Any]]:
        """单局对弈，修复胜负判定"""
        game = ChineseChess()
        game_states = []
        
        for move_count in range(1, 500):  # 提升至500步
            # 记录当前玩家（走棋前）
            current_player = game.current_player
            
            # 检查游戏是否已结束（上一步已将军）
            if game.game_over:
                break
            
            # 检查当前玩家是否被将死
            if game.is_checkmate():
                game.game_over = True
                game.winner = 'black' if current_player == 'red' else 'red'
                break
            
            # 检查是否无棋可走（困毙）
            if not game.get_legal_moves():
                game.game_over = True
                game.winner = 'black' if current_player == 'red' else 'red'
                break
            
            # AI选择走法
            current_ai = self.ai1 if current_player == 'red' else self.ai2
            move = current_ai.get_best_move(game)
            
            if not move:
                # AI无合法走法，判负
                game.game_over = True
                game.winner = 'black' if current_player == 'red' else 'red'
                break
            
            # 执行走法
            board_state_before = game.get_board_state().tolist()
            game.make_move(move)
            
            # 记录数据（修复：记录走棋前的状态和玩家）
            game_states.append({
                'game_id': game_id,
                'move_number': move_count,
                'player': current_player,  # 修复：记录走棋方
                'board_state': board_state_before,  # 修复：记录走棋前状态
                'move': move,
                'piece_type': int(abs(game.board[move[2], move[3]])),
                'captured_piece': int(abs(game.board[move[2], move[3]])) if game.board[move[2], move[3]] != 0 else 0
            })
        
        # 确定最终结果（修复：确保结果正确）
        if game.winner:
            final_result = game.winner
        elif game.game_over:
            # 步数耗尽，按子力价值判断
            red_value = sum(
                game.piece_values.get(abs(piece), 0) 
                for piece in game.board.flatten() if piece > 0
            )
            black_value = sum(
                game.piece_values.get(abs(piece), 0) 
                for piece in game.board.flatten() if piece < 0
            )
            
            if red_value > black_value:
                final_result = 'red'
            elif black_value > red_value:
                final_result = 'black'
            else:
                final_result = 'draw'
        else:
            final_result = 'draw'
        
        # 为所有状态添加结果
        for state in game_states:
            state['result'] = final_result
        
        # 调试输出（前10局）
        if game_id <= 10:
            print(f"调试 - 第{game_id}局: result={final_result}, moves={len(game_states)}, winner={game.winner}")
        
        return game_states
    
    def _save_batch(self, end_game_id: int):
        """保存当前批次数据"""
        start_id = self.batch_start_game
        end_id = end_game_id
        batch_size = len(self.current_batch)
        
        # 构建文件名
        filename = os.path.join(self.output_dir, f'batch_{start_id}_to_{end_id}.json')
        
        # 准备数据
        batch_data = {}
        for train_key, game_states in self.current_batch.items():
            # 提取有效的训练样本
            valid_states = []
            for state in game_states:
                # 过滤掉游戏结束后的状态
                if state['move_number'] <= len(game_states) - 2:
                    valid_states.append({
                        'board_state': state['board_state'],
                        'move': state['move'],
                        'result': state['result'],
                        'player': state['player']
                    })
            batch_data[train_key] = valid_states
        
        # 写入JSON文件
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(batch_data, f, ensure_ascii=False, indent=2)
        
        # 更新批次计数
        self.global_stats['total_batches'] += 1
        
        print(f"\n✓ 已保存批次: {filename} ({batch_size}局)\n")
    
    def _print_batch_progress(self, current_games: int, last_game_time: float):
        """打印批次进度"""
        cpu_usage = get_cpu_usage()
        mem_usage = get_memory_usage()
        
        elapsed = time.time() - self.global_stats['start_time']
        progress = current_games / 1000000 * 100
        
        print(f"\n{'='*80}")
        print(f"进度: {current_games:,} / 1,000,000 局 ({progress:.1f}%)")
        print(f"最近一局: {last_game_time:.2f}秒")
        print(f"已运行: {format_time(elapsed)}")
        print(f"红方胜率: {self.batch_stats['red_wins']/self.batch_stats['total_games']*100:.1f}%")
        print(f"黑方胜率: {self.batch_stats['black_wins']/self.batch_stats['total_games']*100:.1f}%")
        print(f"平局率: {self.batch_stats['draws']/self.batch_stats['total_games']*100:.1f}%")
        print(f"本批次平均步数: {self.batch_stats['total_moves']/self.batch_stats['total_games']:.1f}")
        print(f"CPU使用率: {cpu_usage:.1f}%")
        print(f"内存使用: {mem_usage:.1f} MB")
        print(f"已保存批次: {self.global_stats['total_batches']}")
        print(f"{'='*80}\n")
    
    def _print_final_stats(self):
        """打印最终统计"""
        total_games = self.global_stats['total_games']
        total_time = self.global_stats['total_time']
        
        print("\n" + "="*80)
        print("训练完成！")
        print("="*80)
        print(f"总对局数: {total_games:,}")
        print(f"总用时: {format_time(total_time)}")
        print(f"平均每局时间: {total_time/total_games:.2f}秒")
        print(f"保存批次: {self.global_stats['total_batches']}")
        print(f"输出目录: {self.output_dir}")
        print("="*80)

def main():
    """主函数：启动训练"""
    parser = argparse.ArgumentParser(description="中国象棋AI后台训练程序")
    parser.add_argument(
        "--max-games",
        type=int,
        help="最大对局数，默认1,000,000",
        default=1000000
    )
    
    args = parser.parse_args()
    
    # 创建AI实例（深度2提高质量）
    ai1 = ChessAI('red', search_depth=2)
    ai2 = ChessAI('black', search_depth=2)
    
    # 创建训练器
    trainer = SelfPlayTrainer(ai1, ai2, output_dir="train_data")
    
    # 开始训练
    trainer.run_self_play(max_games=args.max_games)
    
if __name__ == "__main__":
    main()