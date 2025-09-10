import sys
from collections import deque

# sys.setrecursionlimit(1000000)

# 5 x 4 board
board = [
    [1, 2, 2, 3],
    [1, 2, 2, 3],
    [4, 6, 6, 5],
    [4, 7, 8, 5],
    [9, 0, 0, 'a']
]

vertical_blocks = [1, 3, 4, 5]
horizontal_blocks = [6]
big_block = [2]
small_blocks = [7, 8, 9, 'a']

BOARD_WIDTH = 4
BOARD_HEIGHT = 5
DOWN = (1, 0)
UP = (-1, 0)
RIGHT = (0, 1)
LEFT = (0, -1)

# direction mapping
DIR_MAP = {
    UP: "Up",
    DOWN: "Down",
    LEFT: "Left",
    RIGHT: "Right"
}

# get coordinates of blocks:
coords = {}
for b_no in [1, 2, 3, 4, 5, 6, 7, 8, 9, 'a']:
    coords[b_no] = []
    for i in range(len(board)):
        for j in range(len(board[0])):
            if board[i][j] == b_no:
                coords[b_no].append((i, j))



def find_adjacent_blocks(board, x, y):
    # print('empty cell: ', (x, y))
    cells = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    # blocks may or may not can move
    adjacent_blocks = []

    for r2, c2 in cells:
        if 0 <= r2 < BOARD_HEIGHT and 0 <= c2 < BOARD_WIDTH:  # check in bounds condition
            # print((r2,c2))
            adj_b = board[r2][c2]
            if adj_b == 0:
                continue
            # l.append( [[adj_b] , (x2,y2)] )
            adjacent_blocks.append({'block': adj_b, 'pos': (r2, c2), 'empty_cell': (x, y)})

    return adjacent_blocks


def can_block_move_left_right(board, name, point, empty_point, diff):
    col1, row1 = point
    col2, row2 = empty_point

    if diff not in (RIGHT, LEFT):
        return None

    for offset in (1, -1):
        try:
            if (board[col1 + offset][row1] == name and board[col2 + offset][row2] == 0):
                return DIR_MAP[diff]
        except IndexError:
            continue

    return None


def can_block_move_up_down(board, name, point, empty_point, diff):
    col1, row1 = point
    col2, row2 = empty_point

    if diff not in (DOWN, UP):
        return None

    for offset in (1, -1):
        try:
            if (board[col1][row1 + offset] == name and board[col2][row2 + offset] == 0):
                return DIR_MAP[diff]
        except IndexError:
            continue

    return None

def find_possible_moves(board):
    # find 0 or empty spaces in board
    adjacent_blocks_list = []
    moves = []

    for i in range(len(board)):
        for j in range(len(board[0])):
            if board[i][j] == 0:
                adjacent_blocks_list.extend(find_adjacent_blocks(board, i,j))

    # check adjacent blocks if they can move and in what direction
    for b in adjacent_blocks_list:
        id_ = b['block']
        b_pos = b['pos']
        empty_cell = b['empty_cell']
        diff = (empty_cell[0] - b_pos[0], empty_cell[1] - b_pos[1])

        # block_type = None
        direction = None

        if id_ in vertical_blocks:
            # block_type = vertical_blocks['type']
            if diff in (UP, DOWN): 
                direction = DIR_MAP[diff]
            else:
                direction = can_block_move_left_right(board, id_, b_pos, empty_cell, diff)

        elif id_ in horizontal_blocks:
            # block_type = horizontal_blocks['type']
            if diff in (LEFT, RIGHT): 
                direction = DIR_MAP[diff]
            else:
                direction = can_block_move_up_down(board, id_, b_pos, empty_cell, diff)

        elif id_ in big_block:
            # block_type = big_block['type']
            direction = (can_block_move_left_right(board, id_, b_pos, empty_cell, diff) or
                        can_block_move_up_down(board, id_, b_pos, empty_cell, diff))

        elif id_ in small_blocks:
            # block_type = small_blocks['type']
            direction = DIR_MAP.get(diff)  # 1x1 can move in any direction

        if direction:  # only append valid moves
            moves.append((id_, direction))

    # moves = list(dict.fromkeys(moves))
    moves = list(set(moves))
    return moves

def move_block(board, coords, block_id, direction):

    import copy
    # new_board = [row[:] for row in board]  # copy board
    new_board = copy.deepcopy(board)
    new_coords = copy.deepcopy(coords)

    # Direction offsets
    dr, dc = {
        "Up":    (-1, 0),
        "Down":  (1, 0),
        "Left":  (0, -1),
        "Right": (0, 1),
    }[direction]

    # Current coordinates of this block
    block_coords = coords[block_id]

    # new coordinates 
    new_block_coords = [(r + dr, c + dc) for (r, c) in block_coords]

    # print('Old coords:', old_coords)
    # print('New coords:', new_coords)

    # 1. Clear old cells from the board
    for r, c in block_coords:
        new_board[r][c] = 0

    # 2. Fill new cells
    for r, c in new_block_coords:
        new_board[r][c] = block_id

    # 3. Update coordinates
    new_coords[block_id] = new_block_coords

    return new_board, new_coords


state_string = lambda board: ':'.join([''.join([str(x) for x in row ]) for row in board])


def print_board(board):
    for _ in board:
        print('{:^2} | {:^2} | {:^2} | {:^2} |'.format(*[str(x) for x in _]))

final_state_block_2 = [(3, 1), (3, 2), (4, 1), (4, 2)]

solution_path = []

def DFS_stack(initial_board, initial_coords):
    visited = set()
    counter = 0
    parent = {state_string(initial_board): (None, None)}

    # initialize queue
    queue = deque()
    stack = [(initial_board, initial_coords, 0)]   # initialize with starting state
    # queue.append((initial_board, initial_coords, 0))

    # while queue:
    while stack:
        board, coords, depth = stack.pop()
        # board, coords, depth = queue.popleft()

        # print(state_string(board))
        # Skip if already visited
        # if state_string(board) in visited:
        #     print('State Already existed, Returning Back...')
        #     continue

        print()
        print('parent state:')
        parent_state, mm = parent[state_string(board)]
        if parent_state:
            print(mm)
            for x in parent_state.split(':'):
                print(list(x))

            print()
            print_board(board)
            print(coords[mm[0]])

        counter += 1
        print((counter, depth), end='\r')
        # visited.add(state_string(board))


        # Final state check
        if coords[2] == final_state_block_2:
            print("Final State Reached!")
            print_board(board)
            print(counter)
            print('Depth: ', depth)
            return  
        


        moves = find_possible_moves(board)
        print(moves)

        if depth > 100:
            continue
        for move in moves:
            # print('Move: ', move)
            block_id, direction = move
            new_board, new_coords = move_block(board, coords, block_id, direction)

            if state_string(new_board) not in visited:
                # Push next state onto stack instead of recursive call
                parent[state_string(new_board)] = (state_string(board), move)
                new_depth = depth + 1
                visited.add(state_string(board))
                stack.append((new_board, new_coords, new_depth)) 
            else:
                print('State Already existed...', move)


import time

start_time = time.time()

DFS_stack(board, coords)

print('Steps: ', solution_path)
print(f"Time taken: {time.time() - start_time:.2f} seconds")

# 334,567 states stored in memory
