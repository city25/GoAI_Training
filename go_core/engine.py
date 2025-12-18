"""围棋规则引擎（19路标准棋盘）"""
import numpy as np
from typing import List, Tuple, Dict, Set
import copy

class GoGame:
    """围棋规则引擎"""
    
    def __init__(self, board_size: int = 19):
        self.board_size = board_size
        self.board = np.zeros((board_size, board_size), dtype=np.int8)  # 0=空, 1=黑, -1=白
        self.current_player = 1  # 黑先行
        self.game_over = False
        self.winner = None
        self.move_history = []
        self.ko_point = None  # 劫点坐标
        
    def reset(self):
        """重置棋盘"""
        self.board.fill(0)
        self.current_player = 1
        self.game_over = False
        self.winner = None
        self.move_history.clear()
        self.ko_point = None
        
    def get_board_state(self) -> np.ndarray:
        """获取当前棋盘状态"""
        return self.board.copy()
        
    def get_legal_moves(self, player: int = None) -> List[Tuple]:
        """获取所有合法落子位置（包含pass）"""
        if player is None:
            player = self.current_player
            
        moves = []
        
        # 检查所有空点
        for i in range(self.board_size):
            for j in range(self.board_size):
                if self.board[i, j] == 0:
                    # 检查是否违反劫规则
                    test_board = self.board.copy()
                    test_board[i, j] = player
                    captures = self._remove_captures(test_board, -player)
                    
                    # 劫判断：如果提一子且该位置是上一手的劫点
                    if len(captures) == 1 and self.ko_point == captures[0]:
                        # 检查是否恢复上一手棋形
                        if np.array_equal(test_board, self.move_history[-1][0] if self.move_history else self.board):
                            continue
                    
                    moves.append((i, j))
        
        # 允许pass
        moves.append(None)  # Pass
        return moves
    
    def _find_group(self, board: np.ndarray, pos: Tuple) -> Set[Tuple]:
        """查找连通块"""
        player = board[pos[0], pos[1]]
        if player == 0:
            return set()
            
        group = {pos}
        stack = [pos]
        visited = {pos}
        
        while stack:
            x, y = stack.pop()
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.board_size and 0 <= ny < self.board_size:
                    if board[nx, ny] == player and (nx, ny) not in visited:
                        visited.add((nx, ny))
                        group.add((nx, ny))
                        stack.append((nx, ny))
        
        return group
    
    def _get_liberties(self, board: np.ndarray, group: Set[Tuple]) -> Set[Tuple]:
        """计算棋块的气"""
        liberties = set()
        for x, y in group:
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.board_size and 0 <= ny < self.board_size:
                    if board[nx, ny] == 0:
                        liberties.add((nx, ny))
        return liberties
    
    def _remove_captures(self, board: np.ndarray, player: int) -> List[Tuple]:
        """提掉无气的棋子，返回被提位置"""
        captured = []
        visited = set()
        
        for i in range(self.board_size):
            for j in range(self.board_size):
                if board[i, j] == player and (i, j) not in visited:
                    group = self._find_group(board, (i, j))
                    visited.update(group)
                    if not self._get_liberties(board, group):
                        # 无气，提掉
                        for pos in group:
                            board[pos[0], pos[1]] = 0
                            captured.append(pos)
        
        return captured
    
    def is_valid_move(self, move: Tuple) -> bool:
        """判断落子是否合法"""
        if move is None:  # Pass总是合法
            return True
            
        i, j = move
        if self.board[i, j] != 0:
            return False
            
        test_board = self.board.copy()
        test_board[i, j] = self.current_player
        
        # 提掉对方无气棋子
        captures = self._remove_captures(test_board, -self.current_player)
        
        # 检查劫
        if len(captures) == 1 and self.ko_point == captures[0]:
            if self.move_history and np.array_equal(test_board, self.move_history[-1][0]):
                return False
        
        # 检查自杀
        self._remove_captures(test_board, self.current_player)
        if test_board[i, j] == 0:  # 落子被提走
            return False
            
        return True
    
    def make_move(self, move: Tuple) -> bool:
        """执行落子"""
        if self.game_over:
            return False
            
        if not self.is_valid_move(move):
            return False
            
        # 记录当前状态
        old_board = self.board.copy()
        captures = []
        
        if move is not None:  # 不是Pass
            i, j = move
            self.board[i, j] = self.current_player
            
            # 提掉对方无气棋子
            captures = self._remove_captures(self.board, -self.current_player)
            
            # 设置劫点
            if len(captures) == 1:
                self.ko_point = captures[0]
            else:
                self.ko_point = None
        else:
            # Pass时清除劫点
            self.ko_point = None
        
        # 记录历史
        self.move_history.append((old_board, move, self.current_player, captures))
        
        # 切换玩家
        self.current_player = -self.current_player
        
        # 检查游戏结束（连续pass或步数过多）
        if len(self.move_history) >= 2:
            last_two_pass = all(h[1] is None for h in self.move_history[-2:])
            if last_two_pass:
                self._end_game()
        
        return True
    
    def _end_game(self):
        """计算胜负（简易数目法）"""
        self.game_over = True
        
        # 统计领地（简化版：计算每个空格属于哪方）
        territory_score = {1: 0, -1: 0}
        
        for i in range(self.board_size):
            for j in range(self.board_size):
                if self.board[i, j] == 0:
                    # 判断空格归属（看最近的同色棋子）
                    ownership = self._judge_territory((i, j))
                    if ownership:
                        territory_score[ownership] += 1
        
        # 计算总得分：棋子数 + 领地数 + 贴目（黑贴6.5目）
        black_score = np.sum(self.board == 1) + territory_score[1] - 6.5
        white_score = np.sum(self.board == -1) + territory_score[-1]
        
        if black_score > white_score:
            self.winner = 1
        elif white_score > black_score:
            self.winner = -1
        else:
            self.winner = 0  # 平局
    
    def _judge_territory(self, pos: Tuple) -> int:
        """判断空地归属（简化版）"""
        x, y = pos
        directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        nearby_colors = set()
        
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.board_size and 0 <= ny < self.board_size:
                if self.board[nx, ny] != 0:
                    nearby_colors.add(self.board[nx, ny])
        
        if len(nearby_colors) == 1:
            return list(nearby_colors)[0]
        return 0
    
    def pass_move(self):
        """执行Pass"""
        return self.make_move(None)