#!/usr/bin/env python3
"""围棋人机对战程序（简化版）"""
import os
import sys

# 添加路径
_this_dir = os.path.dirname(os.path.abspath(__file__))
_parent_dir = os.path.abspath(os.path.join(_this_dir, ".."))
sys.path.insert(0, _parent_dir)

from go_core import GoGame, GoAI

def print_board(game: GoGame):
    """打印棋盘"""
    print("\n   A B C D E F G H J K L M N O P Q R S T")
    for i in range(19):
        row = f"{i+1:2d} "
        for j in range(19):
            if game.board[i, j] == 1:
                row += "● "
            elif game.board[i, j] == -1:
                row += "○ "
            else:
                row += ". "
        print(row)
    print()

def coord_to_move(coord: str) -> tuple:
    """将坐标转换为落子位置"""
    if coord.lower() in ['pass', 'p']:
        return None
    
    try:
        col = ord(coord[0].upper()) - ord('A')
        if coord[0].upper() > 'J':  # 跳过I
            col -= 1
        
        row = int(coord[1:]) - 1
        return (row, col)
    except:
        return None

def main():
    """主函数：启动人机对战"""
    print("="*60)
    print("围棋 - 人机对战（命令行版）")
    print("="*60)
    
    try:
        depth = int(input("请输入AI难度（1-3，推荐2）: "))
        depth = max(1, min(3, depth))
    except:
        depth = 2
    
    # 初始化
    game = GoGame()
    ai = GoAI(-1, search_depth=depth)  # AI执白
    
    print("\n你是黑棋（●），先手。输入坐标（如D4）或'pass'")
    
    move_count = 0
    while not game.game_over and move_count < 400:
        print_board(game)
        
        if game.current_player == 1:  # 玩家回合
            while True:
                coord = input("你的落子: ").strip()
                move = coord_to_move(coord)
                
                if move is None and coord.lower() not in ['pass', 'p']:
                    print("非法输入！格式如：D4 或 pass")
                    continue
                
                if game.is_valid_move(move):
                    game.make_move(move)
                    move_count += 1
                    break
                else:
                    print("非法落子！请重试。")
        else:  # AI回合
            print("AI思考中...")
            move = ai.get_best_move(game)
            if move:
                game.make_move(move)
                move_count += 1
                print(f"AI落子: {chr(move[1] + ord('A'))}{move[0] + 1}")
            else:
                game.pass_move()
                print("AI选择pass")
    
    # 终局
    print_board(game)
    if game.winner == 1:
        print("黑棋胜！")
    elif game.winner == -1:
        print("白棋胜！")
    else:
        print("平局！")

if __name__ == "__main__":
    main()