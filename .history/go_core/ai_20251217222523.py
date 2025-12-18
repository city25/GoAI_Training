"""基于启发式的围棋AI"""
import numpy as np
import json
import time
import copy
from typing import Tuple, Dict, Any, Optional
from .engine import GoGame
import hashlib

class GoAI:
    """启发式围棋AI（基于模式和快速评估）"""
    
    def __init__(self, player: int, search_depth: int = 2):
        self.player = player  # 1=黑, -1=白
        self.search_depth = search_depth
        
        # 棋子权重（用于快速评估）
        self.position_weights = self._init_position_weights()
        
        # 缓存
        self._transposition_table: Dict[str, float] = {}
        self._cache_hits = 0
        self._cache_misses = 0
        self._eval_count = 0
        self._start_time = 0
        
    def _init_position_weights(self) -> np.ndarray:
        """初始化位置权重（星位和中心更重要）"""
        weights = np.zeros((19, 19))
        
        # 星位和中心区域权重更高
        important_points = [
            (3, 3), (3, 9), (3, 15),
            (9, 3), (9, 9), (9, 15),
            (15, 3), (15, 9), (15, 15),
            (9, 9), (6, 6), (6, 12), (12, 6), (12, 12)
        ]
        
        for x, y in important_points:
            weights[x, y] = 5
        
        # 中心区域
        weights[6:13, 6:13] += 2
        
        # 边角防御权重
        weights[0:3, 0:3] = -3  # 角落先手不利
        weights[0:3, -3:] = -3
        weights[-3:, 0:3] = -3
        weights[-3:, -3:] = -3
        
        return weights
        
    def _compute_board_hash(self, board: np.ndarray) -> str:
        """计算棋盘哈希"""
        return hashlib.md5(board.tobytes()).hexdigest()
    
    def evaluate_board(self, game: GoGame) -> float:
        """评估棋盘局面"""
        board_hash = self._compute_board_hash(game.board)
        cache_key = f"{board_hash}_{self.player}"
        
        if cache_key in self._transposition_table:
            self._cache_hits += 1
            return self._transposition_table[cache_key]
        
        self._cache_misses += 1
        self._eval_count += 1
        
        # 快速评估：棋子数 + 位置权重 + 领地估算
        score = 0
        
        # 1. 棋子价值
        black_pieces = np.sum(game.board == 1)
        white_pieces = np.sum(game.board == -1)
        piece_diff = (black_pieces - white_pieces) * self.player
        
        # 2. 位置权重
        my_stones = game.board == self.player
        pos_score = np.sum(self.position_weights * my_stones)
        
        # 3. 领地估算（简化）
        territory_score = self._estimate_territory(game)
        
        # 综合评分
        score = piece_diff * 10 + pos_score + territory_score * 5
        
        # 如果游戏结束，胜负权重加大
        if game.game_over:
            if game.winner == self.player:
                score += 10000
            elif game.winner == -self.player:
                score -= 10000
        
        self._transposition_table[cache_key] = score
        return score
    
    def _estimate_territory(self, game: GoGame) -> float:
        """简化版领地估算"""
        score = 0
        for i in range(game.board_size):
            for j in range(game.board_size):
                if game.board[i, j] == 0:
                    owner = game._judge_territory((i, j))
                    if owner == self.player:
                        score += 1
                    elif owner == -self.player:
                        score -= 1
        return score
    
    def get_best_move(self, game: GoGame) -> Optional[Tuple]:
        """获取最佳落子位置"""
        legal_moves = game.get_legal_moves(self.player)
        if not legal_moves:
            return None
        
        # 优先评估靠近棋盘的落子
        legal_moves.sort(key=lambda m: self._move_priority(m, game), reverse=True)
        
        best_score = float('-inf')
        best_move = None
        
        self._start_time = time.time()
        
        # 限制搜索范围（最多评估50个候选点）
        candidate_moves = legal_moves[:50]
        
        for move in candidate_moves:
            if time.time() - self._start_time > 5:  # 超时保护
                break
                
            test_game = copy.deepcopy(game)
            test_game.make_move(move)
            
            score = self._minimax(test_game, self.search_depth - 1, float('-inf'), float('inf'), False)
            
            if score > best_score:
                best_score = score
                best_move = move
        
        # 清理缓存
        if len(self._transposition_table) > 100000:
            self._transposition_table.clear()
        
        return best_move
    
    def _move_priority(self, move: Optional[Tuple], game: GoGame) -> int:
        """评估落子优先级"""
        if move is None:
            return -100  # Pass优先级较低
        
        i, j = move
        
        # 优先占据棋盘中心
        center_dist = abs(i - 9) + abs(j - 9)
        priority = 20 - center_dist
        
        # 靠近已有棋子
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            ni, nj = i + dx, j + dy
            if 0 <= ni < 19 and 0 <= nj < 19:
                if game.board[ni, nj] != 0:
                    priority += 5
        
        return priority
    
    def _minimax(self, game: GoGame, depth: int, alpha: float, beta: float, maximizing: bool) -> float:
        """Minimax搜索"""
        board_hash = self._compute_board_hash(game.board)
        cache_key = f"{board_hash}_{depth}_{maximizing}"
        
        if cache_key in self._transposition_table:
            return self._transposition_table[cache_key]
        
        if depth == 0 or game.game_over:
            return self.evaluate_board(game)
        
        if maximizing:
            max_eval = float('-inf')
            moves = game.get_legal_moves(self.player)[:30]  # 限制分支
            for move in moves:
                test_game = copy.deepcopy(game)
                test_game.make_move(move)
                eval_score = self._minimax(test_game, depth - 1, alpha, beta, False)
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break
            self._transposition_table[cache_key] = max_eval
            return max_eval
        else:
            min_eval = float('inf')
            opponent = -self.player
            moves = game.get_legal_moves(opponent)[:30]
            for move in moves:
                test_game = copy.deepcopy(game)
                test_game.make_move(move)
                eval_score = self._minimax(test_game, depth - 1, alpha, beta, True)
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break
            self._transposition_table[cache_key] = min_eval
            return min_eval
    
    def get_stats(self) -> Dict[str, Any]:
        """获取性能统计"""
        return {
            'cache_hits': self._cache_hits,
            'cache_misses': self._cache_misses,
            'cache_hit_rate': self._cache_hits / max(self._cache_hits + self._cache_misses, 1),
            'eval_count': self._eval_count,
            'table_size': len(self._transposition_table)
        }