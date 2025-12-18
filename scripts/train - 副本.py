#!/usr/bin/env python3
"""后台训练脚本 - 持续运行版本"""
import sys
import os
import json
import time
import argparse
from datetime import datetime
from typing import Optional

# 添加路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from chess_core import ChineseChess, ChessAI
from chess_core.utils import get_cpu_usage, get_memory_usage, format_time

class SelfPlayTrainer:
    """自我对弈训练系统（批次保存版）"""
    
    def __init__(self, ai1: ChessAI, ai2: ChessAI, output_dir: str = "train_data"):
        self.ai1 = ai1
        self.ai2 = ai2
        
        # 创建训练数据目录（上一层目录）
        self.output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), output_dir)
        os.makedirs(self.output_dir, exist_ok=True)
        print(f"训练数据将保存到: {self.output_dir}")
        
        # 批次管理
        self.current_batch = {}  # 当前批次数据 {train_id: game_states}
        self.batch_start_game = 1  # 当前批次起始局数
        
        # 批次统计（当前批次）
        self.batch_stats = {
            'total_games': 0,
            'red_wins': 0,
            'black_wins': 0,
            'total_moves': 0,
        }
        
        # 全局统计（所有批次）
        self.global_stats = {
            'total_games': 0,
            'total_batches': 0,
            'red_wins': 0,  # 添加全局红方胜场
            'black_wins': 0,  # 添加全局黑方胜场
            'start_time': time.time(),
        }
        
    def run_self_play(self, max_games: int = 1000000, batch_size: int = 1000):
        """
        运行自我对弈训练
        
        Args:
            max_games: 最大对局数，默认1,000,000
            batch_size: 每批次保存的局数，默认1000
        """
        print("="*80)
        print("中国象棋AI自我对弈训练系统（批次保存版）")
        print("="*80)
        print(f"AI搜索深度: {self.ai1.search_depth}")
        print(f"总训练局数: {max_games:,}")
        print(f"每批次局数: {batch_size:,}")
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
                
                # 记录胜负（同时更新批次和全局统计）
                result = game_states[-1]['result'] if game_states else 'draw'
                if result == 'red':
                    self.batch_stats['red_wins'] += 1
                    self.global_stats['red_wins'] += 1
                elif result == 'black':
                    self.batch_stats['black_wins'] += 1
                    self.global_stats['black_wins'] += 1
                
                # 达到批次大小时保存
                if game_id % batch_size == 0:
                    self._save_batch(game_id)
                    self._print_batch_progress(game_id, game_duration, batch_size)
                    
                    # 重置批次数据
                    self.current_batch = {}
                    self.batch_start_game = game_id + 1
                    self.batch_stats = {
                        'total_games': 0,
                        'red_wins': 0,
                        'black_wins': 0,
                        'total_moves': 0,
                    }
                
                # 休眠释放CPU
                time.sleep(0.005)  # 5ms
                
        except KeyboardInterrupt:
            print("\n\n检测到 Ctrl+C，正在保存数据...")
            # 保存剩余批次
            if self.current_batch:
                self._save_batch(game_id)
        
        except Exception as e:
            print(f"\n\n发生错误: {e}")
            if self.current_batch:
                self._save_batch(game_id)
        
        finally:
            self.global_stats['end_time'] = time.time()
            self.global_stats['total_time'] = self.global_stats['end_time'] - self.global_stats['start_time']
            self._print_final_stats()
        
    def _play_single_game(self, game_id: int) -> list:
        """单局对弈，返回所有棋盘状态"""
        game = ChineseChess()
        game_states = []
        
        for move_count in range(1, 200):  # 最大200步防止死循环
            current_ai = self.ai1 if game.current_player == 'red' else self.ai2
            
            # 记录当前棋盘状态（10x9矩阵）
            board_state = game.get_board_state().tolist()
            
            # AI选择走法
            move = current_ai.get_best_move(game)
            if not move:
                break
            
            # 执行走法
            game.make_move(move)
            
            # 记录完整数据（包含元信息）
            game_states.append({
                'game_id': game_id,
                'move_number': move_count,
                'player': game.current_player,
                'board_state': board_state,  # 10x9矩阵，其中x为实际权重值
                'move': move,
                'piece_type': int(abs(game.board[move[2], move[3]])),
                'captured_piece': int(abs(game.board[move[2], move[3]])) if game.board[move[2], move[3]] != 0 else 0
            })
            
            if game.game_over:
                break
        
        # 添加结果
        result = game.winner if game.winner else 'draw'
        for state in game_states:
            state['result'] = result
        
        return game_states
    
    def _save_batch(self, end_game_id: int):
        """保存当前批次数据"""
        start_id = self.batch_start_game
        end_id = end_game_id
        batch_size = len(self.current_batch)
        
        # 构建文件名
        filename = os.path.join(self.output_dir, f'train_{start_id}_to_{end_id}.json')
        
        # 准备数据：只提取board_state矩阵，按局组织
        batch_data = {}
        total_states = 0  # 统计总状态数
        for train_key, game_states in self.current_batch.items():
            # 提取每步的board_state（这才是实际的棋盘权重矩阵）
            board_states = [state['board_state'] for state in game_states]
            batch_data[train_key] = board_states
            total_states += len(board_states)
        
        # 写入JSON文件
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(batch_data, f, ensure_ascii=False, indent=2)
        
        # 更新批次计数
        self.global_stats['total_batches'] += 1
        
        # 清理AI缓存防止内存泄漏
        if len(self.ai1._transposition_table) > 50000:
            self.ai1._transposition_table.clear()
        if len(self.ai2._transposition_table) > 50000:
            self.ai2._transposition_table.clear()
        
        print(f"\n✓ 已保存批次: {filename} ({batch_size}局, {total_states}个状态)\n")
    
    def _print_batch_progress(self, current_games: int, last_game_time: float, batch_size: int):
        """打印批次进度"""
        cpu_usage = get_cpu_usage()
        mem_usage = get_memory_usage()
        
        elapsed = time.time() - self.global_stats['start_time']
        progress = current_games / 1000000 * 100
        
        # 全局胜率（修复bug：显示整体而非仅本批次）
        if self.global_stats['total_games'] > 0:
            global_red_rate = self.global_stats['red_wins'] / self.global_stats['total_games'] * 100
            global_black_rate = self.global_stats['black_wins'] / self.global_stats['total_games'] * 100
        else:
            global_red_rate = global_black_rate = 0
        
        # 本批次胜率
        if self.batch_stats['total_games'] > 0:
            batch_red_rate = self.batch_stats['red_wins'] / self.batch_stats['total_games'] * 100
            batch_black_rate = self.batch_stats['black_wins'] / self.batch_stats['total_games'] * 100
            batch_avg_moves = self.batch_stats['total_moves'] / self.batch_stats['total_games']
        else:
            batch_red_rate = batch_black_rate = 0
            batch_avg_moves = 0
        
        print(f"\n{'='*80}")
        print(f"进度: {current_games:,} / 1,000,000 局 ({progress:.1f}%)")
        print(f"最近一局: {last_game_time:.2f}秒")
        print(f"已运行: {format_time(elapsed)}")
        print(f"全局红方胜率: {global_red_rate:.1f}%")
        print(f"全局黑方胜率: {global_black_rate:.1f}%")
        print(f"本批次红方胜率: {batch_red_rate:.1f}%")
        print(f"本批次黑方胜率: {batch_black_rate:.1f}%")
        print(f"本批次平均步数: {batch_avg_moves:.1f}")
        print(f"CPU使用率: {cpu_usage:.1f}%")
        print(f"内存使用: {mem_usage:.1f} MB")
        print(f"已保存批次: {self.global_stats['total_batches']}")
        print(f"{'='*80}\n")
    
    def _print_final_stats(self):
        """打印最终统计"""
        total_games = self.global_stats['total_games']
        total_time = self.global_stats['total_time']
        
        # 计算全局胜率
        if total_games > 0:
            global_red_rate = self.global_stats['red_wins'] / total_games * 100
            global_black_rate = self.global_stats['black_wins'] / total_games * 100
        else:
            global_red_rate = global_black_rate = 0
        
        print("\n" + "="*80)
        print("训练完成！")
        print("="*80)
        print(f"总对局数: {total_games:,}")
        print(f"总用时: {format_time(total_time)}")
        print(f"平均每局时间: {total_time/total_games:.2f}秒")
        print(f"全局红方胜率: {global_red_rate:.1f}%")
        print(f"全局黑方胜率: {global_black_rate:.1f}%")
        print(f"保存批次: {self.global_stats['total_batches']}")
        print(f"输出目录: {self.output_dir}")
        print(f"预计文件数: {total_games // 10000} 个")
        print("="*80)

def main():
    """主函数：启动训练"""
    parser = argparse.ArgumentParser(description="中国象棋AI后台训练程序（批次保存版）")
    parser.add_argument(
        "--max-games",
        type=int,
        help="最大对局数，默认1,000,000",
        default=1000000
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        help="每批次保存的局数，默认100",
        default=100
    )
    
    args = parser.parse_args()
    
    print("="*80)
    print("中国象棋AI后台训练程序")
    print("="*80)
    print(f"训练局数: {args.max_games:,}")
    print(f"批次大小: {args.batch_size:,}")
    
    # 创建AI实例（深度1平衡速度和质量）
    ai1 = ChessAI('red', search_depth=1)
    ai2 = ChessAI('black', search_depth=1)
    
    # 创建训练器
    trainer = SelfPlayTrainer(ai1, ai2)
    
    # 开始训练
    trainer.run_self_play(max_games=args.max_games, batch_size=args.batch_size)
    
if __name__ == "__main__":
    main()


