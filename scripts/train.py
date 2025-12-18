#!/usr/bin/env python3
"""围棋自博弈训练脚本 - 批次保存版"""
import sys
import os
import json
import time
import argparse
import copy
from typing import Dict, List, Any, Optional
import multiprocessing

# 添加路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from go_core import GoGame, GoAI
from go_core.utils import get_cpu_usage, get_memory_usage, format_time

class SelfPlayTrainer:
    """围棋自我对弈训练系统"""
    
    def __init__(self, ai1: GoAI, ai2: GoAI, output_dir: str = "train_data"):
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
            'black_wins': 0,
            'white_wins': 0,
            'draws': 0,
            'total_moves': 0,
        }
        
        # 全局统计
        self.global_stats = {
            'total_games': 0,
            'total_batches': 0,
            'start_time': time.time(),
        }
        
    def run_self_play(self, max_games: int = 50000, batch_size: int = 100,
                      shared_total: Optional[multiprocessing.Value] = None,
                      total_target: Optional[int] = None,
                      lock: Optional["multiprocessing.Lock"] = None,
                      proc_id: int = 0):
        """运行自我对弈训练"""
        print("="*80)
        print("围棋AI自我对弈训练系统")
        print("="*80)
        print(f"AI搜索深度: {self.ai1.search_depth}")
        print(f"总训练局数: {max_games:,}")
        print(f"每批次局数: {batch_size:,}")
        print(f"保存目录: {self.output_dir}")
        print("="*80)
        
        try:
            for game_id in range(1, max_games + 1):
                # 并行模式下检查全局计数是否已达到目标
                if shared_total is not None and total_target is not None and lock is not None:
                    with lock:
                        if shared_total.value >= total_target:
                            print(f"进程{proc_id}: 检测到已达到总局数 {total_target}，停止。")
                            break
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

                # 并行模式下增加全局计数并检查是否达到目标
                if shared_total is not None and total_target is not None and lock is not None:
                    with lock:
                        shared_total.value += 1
                        current_total = shared_total.value
                    if current_total >= total_target:
                        print(f"进程{proc_id}: 已完成第 {current_total} 局，达到目标 {total_target}。保存并退出。")
                        # 保存当前批次并退出
                        if self.current_batch:
                            self._save_batch(game_id)
                        break
                
                # 记录胜负
                result = game_states[-1]['result'] if game_states else 0
                if result == 1:
                    self.batch_stats['black_wins'] += 1
                elif result == -1:
                    self.batch_stats['white_wins'] += 1
                else:
                    self.batch_stats['draws'] += 1
                
                # 达到批次大小时保存
                if game_id % batch_size == 0:
                    self._save_batch(game_id)
                    self._print_batch_progress(game_id, game_duration, batch_size)
                    
                    # 重置批次数据
                    self.current_batch = {}
                    self.batch_start_game = game_id + 1
                    self.batch_stats = {
                        'total_games': 0,
                        'black_wins': 0,
                        'white_wins': 0,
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
        """单局对弈"""
        game = GoGame()
        game_states = []
        
        for move_count in range(1, 400):  # 最大400手
            current_player = game.current_player
            
            # 检查游戏是否已结束
            if game.game_over:
                break
            
            # 选择AI
            current_ai = self.ai1 if current_player == 1 else self.ai2
            
            # 获取落子
            move = current_ai.get_best_move(game)
            
            if move is None:  # AI选择Pass
                game.pass_move()
            else:
                game.make_move(move)
            
            # 记录状态（使用走棋前的盘面）
            board_state_before = game.move_history[-1][0].tolist() if game.move_history else game.get_board_state().tolist()
            
            game_states.append({
                'game_id': game_id,
                'move_number': move_count,
                'player': current_player,
                'board_state': board_state_before,  # 19x19矩阵
                'move': move,  # None或(i,j)
                'captured_count': len(game.move_history[-1][3]) if game.move_history else 0
            })
        
        # 确定最终结果
        result = game.winner if game.winner else 0
        for state in game_states:
            state['result'] = result
        
        return game_states
    
    def _save_batch(self, end_game_id: int):
        """保存当前批次数据"""
        start_id = self.batch_start_game
        end_id = end_game_id
        batch_size = len(self.current_batch)
        
        # 构建文件名
        filename = os.path.join(self.output_dir, f'batch_{start_id}_to_{end_id}.json')
        
        # 准备数据：提取有效训练样本
        batch_data = {}
        for train_key, game_states in self.current_batch.items():
            valid_states = []
            for state in game_states:
                # 过滤最后几步（避免终局噪声）
                if state['move_number'] <= len(game_states) - 5:
                    valid_states.append({
                        'board_state': state['board_state'],
                        'move': state['move'],
                        'player': state['player'],
                        'result': state['result']
                    })
            batch_data[train_key] = valid_states
        
        # 写入JSON
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(batch_data, f, ensure_ascii=False, indent=2)
        
        # 更新批次计数
        self.global_stats['total_batches'] += 1
        
        print(f"\n✓ 已保存批次: {filename} ({batch_size}局)\n")
    
    def _print_batch_progress(self, current_games: int, last_game_time: float, batch_size: int):
        """打印批次进度"""
        cpu_usage = get_cpu_usage()
        mem_usage = get_memory_usage()
        
        elapsed = time.time() - self.global_stats['start_time']
        progress = current_games / 50000 * 100
        
        print(f"\n{'='*80}")
        print(f"进度: {current_games:,} / 50,000 局 ({progress:.1f}%)")
        print(f"最近一局: {last_game_time:.2f}秒")
        print(f"已运行: {format_time(elapsed)}")
        print(f"黑棋胜率: {self.batch_stats['black_wins']/self.batch_stats['total_games']*100:.1f}%")
        print(f"白棋胜率: {self.batch_stats['white_wins']/self.batch_stats['total_games']*100:.1f}%")
        print(f"平局率: {self.batch_stats['draws']/self.batch_stats['total_games']*100:.1f}%")
        print(f"本批次平均手数: {self.batch_stats['total_moves']/self.batch_stats['total_games']:.1f}")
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


def worker_process(proc_id: int, batch_size: int, depth: int,
                   shared_total: multiprocessing.Value,
                   total_target: int,
                   lock: multiprocessing.Lock):
    """在子进程中运行训练器直到达到全局目标局数"""
    ai1 = GoAI(1, search_depth=depth)
    ai2 = GoAI(-1, search_depth=depth)
    trainer = SelfPlayTrainer(ai1, ai2, output_dir=f"train_data/proc_{proc_id}")
    trainer.run_self_play(max_games=total_target, batch_size=batch_size,
                          shared_total=shared_total, total_target=total_target,
                          lock=lock, proc_id=proc_id)

def main():
    """主函数：启动训练"""
    parser = argparse.ArgumentParser(description="围棋AI后台训练程序")
    parser.add_argument(
        "--max-games",
        type=int,
        help="最大对局数，默认50,000",
        default=50000
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        help="每批次保存的局数，默认100",
        default=100
    )
    
    args = parser.parse_args()
    
    print("="*80)
    print("围棋AI后台训练程序（并行模式：10 进程，目标 10,000 局）")
    print("="*80)
    print(f"请求训练局数: {args.max_games:,}")
    print(f"批次大小: {args.batch_size:,}")

    # 并行训练配置
    total_target = 10000
    num_procs = 10
    depth = 2

    print(f"启动 {num_procs} 个进程并行训练，目标总局数: {total_target}")

    # 共享计数与锁
    # 在 Windows 上使用 spawn 启动方式
    try:
        multiprocessing.set_start_method('spawn')
    except RuntimeError:
        pass

    shared_total = multiprocessing.Value('i', 0)
    lock = multiprocessing.Lock()

    processes = []
    for i in range(num_procs):
        p = multiprocessing.Process(target=worker_process, args=(i+1, args.batch_size, depth, shared_total, total_target, lock))
        p.start()
        processes.append(p)

    try:
        for p in processes:
            p.join()
    except KeyboardInterrupt:
        print("检测到 Ctrl+C，正在终止子进程...")
        for p in processes:
            p.terminate()
        for p in processes:
            p.join()
    
if __name__ == "__main__":
    main()