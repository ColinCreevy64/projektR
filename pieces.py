import pygame

class Piece:
    def __init__(self, i, j, side, visualize):
        self.i = i
        self.j = j
        self.side = side
        self.visualize = visualize

    def __str__(self):
        return f"{self.show} at ({self.i}, {self.j})"

    def valid_position(self, i, j):
        if i >= 0 and i <= 7 and j >= 0 and j <= 7:
            return True
        return False

    def occupied(self, i, j, board, side):
        if not self.valid_position(i, j):
            return 0
        
        if board[8 * i + j] == 0:
            return 0

        elif (board[8 * i + j] > 0 and side > 0) or (board[8 * i + j] < 0 and side < 0):
            return 1
        else:
            return -1

class Pawn(Piece): 
    def __init__(self, i, j, side, visualize):
        super().__init__(i, j, side, visualize)
        self.valid_moves = [0] * 4
        self.attacking = ['x'] * 4
        self.abs = 1
        self.show = 'P'
        if self.visualize:
            self.white = pygame.image.load('icons/pawn-w.svg').convert()
            self.black = pygame.image.load('icons/pawn-b.svg').convert()

    def valid_positions(self, board, check, king):
        self.valid_moves = [0] * 4
        self.attacking = ['x'] * 4
        new_check = []
        prevent_mate = False

        if not check:
            for i in range(3):
                if self.valid_position(self.i-self.side, self.j+self.side*(-1+i)):
                    self.valid_moves[i] = -1
                    self.attacking[i] = (self.i-self.side) * 8 + (self.j+self.side*(-1+i))
            if self.valid_moves[0] and self.occupied(self.i-self.side, self.j-self.side, board, self.side) == -1:
                self.valid_moves[0] = 1
                if self.i-self.side == king.i and self.j-self.side == king.j:
                    new_check.append(self.i * 8 + self.j)
            if self.valid_moves[1] and self.occupied(self.i-self.side, self.j, board, self.side) == 0:
                self.valid_moves[1] = 1
            if self.valid_moves[2] and self.occupied(self.i-self.side, self.j+self.side, board, self.side) == -1:
                self.valid_moves[2] = 1
                if self.i-self.side == king.i and self.j+self.side == king.j:
                    new_check.append(self.i * 8 + self.j)

            if (self.i == 1 and self.side == -1) or (self.i == 6 and self.side == 1):
                self.valid_moves[3] = -1
                self.attacking[3] = (self.i-self.side*2) * 8 + self.j
                if self.occupied(self.i-self.side, self.j, board, self.side) == 0 and self.occupied(self.i-self.side*2, self.j, board, self.side) == 0:
                    self.valid_moves[3] = 1

        else:
            for i in range(3):
                if self.valid_position(self.i-self.side, self.j+self.side*(-1+i)):
                    self.valid_moves[i] = -1
                    self.attacking[i] = (self.i-self.side) * 8 + (self.j+self.side*(-1+i))
            if self.valid_moves[0] and self.occupied(self.i-self.side, self.j-self.side, board, self.side) == -1 and ((self.i-self.side) * 8 + (self.j-self.side)) in check:
                prevent_mate = True
                self.valid_moves[0] = 1
                if self.i-self.side == king.i and self.j-self.side == king.j:
                    new_check.append(self.i * 8 + self.j)
            if self.valid_moves[1] and self.occupied(self.i-self.side, self.j, board, self.side) == 0 and ((self.i-self.side) * 8 + self.j) in check:
                prevent_mate = True
                self.valid_moves[1] = 1
            if self.valid_moves[2] and self.occupied(self.i-self.side, self.j+self.side*1, board, self.side) == -1 and ((self.i-self.side) * 8 + (self.j+(self.side * 1))) in check:
                prevent_mate = True
                self.valid_moves[2] = 1
                if self.i-self.side == king.i and self.j+self.side == king.j:
                    new_check.append(self.i * 8 + self.j)

            if (self.i == 1 and self.side == -1) or (self.i == 6 and self.side == 1):
                self.valid_moves[3] = -1
                self.attacking[3] = (self.i-self.side*2) * 8 + self.j
                if self.occupied(self.i-self.side, self.j, board, self.side) == 0 and self.occupied(self.i-self.side*2, self.j, board, self.side) == 0 and ((self.i-self.side*2) * 8 + self.j) in check:
                    prevent_mate = True
                    self.valid_moves[3] = 1

        return new_check, prevent_mate

class Rook(Piece):
    def __init__(self, i, j, side, visualize):
        super().__init__(i, j, side, visualize)
        self.valid_moves = [0] * 14
        self.attacking = ['x'] * 14
        self.abs = 2
        self.show = 'R'
        if self.visualize:
            self.white = pygame.image.load('icons/rook-w.svg').convert()
            self.black = pygame.image.load('icons/rook-b.svg').convert()

    def check_side(self, valid_moves, useX, useY, checked, board, king, check, attacking):
        new_check = []
        prevent_mate = False

        if checked == len(self.valid_moves):
            return valid_moves, checked, attacking, new_check, prevent_mate
        
        # check 
        increment = 0
        occ = self.occupied(self.i + useX * self.side * (increment+1), self.j + useY * self.side * (increment+1), board, self.side)
        while self.valid_position(self.i + useX * self.side * (increment+1),  self.j + useY * self.side * (increment+1)) and occ == 0:
            increment += 1
            occ = self.occupied(self.i + useX * self.side * (increment+1),  self.j + useY * self.side * (increment+1), board, self.side)
        increment += 1
        if self.valid_position(self.i + useX * self.side * increment,  self.j + useY * self.side * increment):
            if occ == -1:
                if check:
                    if ((self.i + useX * self.side * increment) * 8 + (self.j + useY * self.side * increment)) in check:
                        prevent_mate = True
                        valid_moves[checked + increment - 1] = 1
                        attacking[checked + increment - 1] = (self.i + useX * self.side * increment) * 8 + (self.j + useY * self.side * increment)
                else:
                    valid_moves[checked + increment - 1] = 1
                    attacking[checked + increment - 1] = (self.i + useX * self.side * increment) * 8 + (self.j + useY * self.side * increment)
            else:
                if check:
                    if ((self.i + useX * self.side * increment) * 8 + (self.j + useY * self.side * increment)) in check:
                        prevent_mate = True
                        valid_moves[checked + increment - 1] = -1
                        attacking[checked + increment - 1] = (self.i + useX * self.side * increment) * 8 + (self.j + useY * self.side * increment)
                else:
                    valid_moves[checked + increment - 1] = -1
                    attacking[checked + increment - 1] = (self.i + useX * self.side * increment) * 8 + (self.j + useY * self.side * increment)
        if self.i + useX * self.side * increment == king.i and self.j + useY * self.side * increment == king.j:
            if self.valid_position(self.i + useX * self.side * (increment + 1),  self.j + useY * self.side * (increment + 1)):
                valid_moves[checked + increment] = -1
                attacking[checked + increment] = (self.i + useX * self.side * (increment + 1)) * 8 + (self.j + useY * self.side * (increment + 1))
            new_check.append(self.i * 8 + self.j)
        increment -= 1
        if useX:              
            for i in range(increment):  
                if check:
                    if ((self.i + useX * self.side * (i + 1)) * 8 + self.j) in check:
                        prevent_mate = True
                        valid_moves[checked + i] = 1
                        attacking[checked + i] = (self.i + useX * self.side * (i + 1)) * 8 + self.j
                        if new_check:
                            new_check.append((self.i + useX * self.side * (i + 1)) * 8 + self.j)
                else:
                    valid_moves[checked + i] = 1 
                    attacking[checked + i] = (self.i + useX * self.side * (i + 1)) * 8 + self.j  
                    if new_check:
                        new_check.append((self.i + useX * self.side * (i + 1)) * 8 + self.j)                 
            if useX == 1:
                if self.side == -1:
                    checked += self.i
                else:
                    checked += 7 - self.i
            else:
                if self.side == -1:
                    checked += 7 - self.i
                else:
                    checked += self.i

        elif useY:              
            for i in range(increment):
                if check:
                    if (self.i * 8 + (self.j + useY * self.side * (i + 1))) in check:
                        prevent_mate = True
                        valid_moves[checked + i] = 1
                        attacking[checked + i] = self.i * 8 + (self.j + useY * self.side * (i + 1))
                        if new_check:
                            new_check.append(self.i * 8 + (self.j + useY * self.side * (i + 1)))
                else:
                    valid_moves[checked + i] = 1
                    attacking[checked + i] = self.i * 8 + (self.j + useY * self.side * (i + 1))
                    if new_check:
                        new_check.append(self.i * 8 + (self.j + useY * self.side * (i + 1)))
            if useY == 1:
                if self.side == -1:
                    checked += self.j
                else:
                    checked += 7 - self.j
            else:
                if self.side == -1:
                    checked += 7 - self.j
                else:
                    checked += self.j                

        return valid_moves, checked, attacking, new_check, prevent_mate

    def valid_positions_public(self, board, check, king):
        valid_moves = [0] * 14
        attacking = ['x'] * 14
        checked = 0
        new_check = []
        prevent_mate = False

        # check above
        valid_moves, checked, attacking, nc, pm = self.check_side(valid_moves, -1, 0, checked, board, king, check, attacking)
        if nc:
            new_check = nc.copy()
        if pm:
            prevent_mate = True
        # check right
        valid_moves, checked, attacking, nc, pm = self.check_side(valid_moves, 0, 1, checked, board, king, check, attacking)
        if nc:
            new_check = nc.copy()
        if pm:
            prevent_mate = True
        # check left
        valid_moves, checked, attacking, nc, pm = self.check_side(valid_moves, 0, -1, checked, board, king, check, attacking)
        if nc:
            new_check = nc.copy()
        if pm:
            prevent_mate = True
        # check below
        valid_moves, checked, attacking, nc, pm = self.check_side(valid_moves, 1, 0, checked, board, king, check, attacking)
        if nc:
            new_check = nc.copy()
        if pm:
            prevent_mate = True

        return valid_moves, attacking, new_check, prevent_mate

    def valid_positions(self, board, check, king):
        self.valid_moves, self.attacking, new_check, prevent_mate = self.valid_positions_public(board, check, king)

        return new_check, prevent_mate

class Knight(Piece):
    def __init__(self, i, j, side, visualize):
        super().__init__(i, j, side, visualize)
        self.valid_moves = [0] * 8
        self.attacking = ['x'] * 8
        self.abs = 3
        self.show = 'H'
        if self.visualize:
            self.white = pygame.image.load('icons/knight-w.svg').convert()
            self.black = pygame.image.load('icons/knight-b.svg').convert()

    def valid_positions(self, board, check, king):
        self.valid_moves = [0] * 8
        self.attacking = ['x'] * 8
        new_check = []
        prevent_mate = False

        possible_moves = [[self.i-(self.side * 2), self.j-(self.side * 1)], [self.i-(self.side * 2), self.j+(self.side * 1)], [self.i-(self.side * 1), self.j-(self.side * 2)], [self.i-(self.side * 1), self.j+(self.side * 2)], [self.i+(self.side * 1), self.j-(self.side * 2)], [self.i+(self.side * 1), self.j+(self.side * 2)], [self.i+(self.side * 2), self.j-(self.side * 1)], [self.i+(self.side * 2), self.j+(self.side * 1)]]

        for i in range(8):
            if self.valid_position(possible_moves[i][0], possible_moves[i][1]):
                self.valid_moves[i] = -1
                self.attacking[i] = possible_moves[i][0] * 8 + possible_moves[i][1]
                if self.occupied(possible_moves[i][0], possible_moves[i][1], board, self.side) <= 0:
                    if check:
                        if (possible_moves[i][0] * 8 + possible_moves[i][1]) in check:
                            prevent_mate = True
                            self.valid_moves[i] = 1
                    else:
                        self.valid_moves[i] = 1

                    if possible_moves[i][0] == king.i and possible_moves[i][1] == king.j:
                        new_check.append(self.i * 8 + self.j)

        return new_check, prevent_mate

class Bishop(Piece):
    def __init__(self, i, j, side, visualize):
        super().__init__(i, j, side, visualize)
        self.valid_moves = [0] * 13
        self.attacking = ['x'] * 13
        self.abs = 4
        self.show = 'B'
        if self.visualize:
            self.white = pygame.image.load('icons/bishop-w.svg').convert()
            self.black = pygame.image.load('icons/bishop-b.svg').convert()        

    def check_side(self, valid_moves, useX, useY, checked, board, king, check, attacking):
        increment = 0
        new_check = []
        prevent_mate = False

        if checked == len(self.valid_moves):
            return valid_moves, checked, attacking, new_check, prevent_mate

        # check 
        occ = self.occupied(self.i + useX * self.side * (increment+1), self.j + useY * self.side * (increment+1), board, self.side)
        while self.valid_position(self.i + useX * self.side * (increment+1), self.j + useY * self.side * (increment+1)) and occ == 0:
            increment += 1
            occ = self.occupied(self.i + useX * self.side * (increment+1), self.j + useY * self.side * (increment+1), board, self.side)
        if self.valid_position(self.i + useX * self.side * (increment+1), self.j + useY * self.side * (increment+1)):
            if occ == -1:
                if check:
                    if ((self.i + useX * self.side * (increment+1)) * 8 + (self.j + useY * self.side * (increment+1))) in check:
                        prevent_mate = True
                        valid_moves[checked + increment] = 1
                        attacking[checked + increment] = (self.i + useX * self.side * (increment+1)) * 8 + (self.j + useY * self.side * (increment+1))
                else:
                    valid_moves[checked + increment] = 1
                    attacking[checked + increment] = (self.i + useX * self.side * (increment+1)) * 8 + (self.j + useY * self.side * (increment+1))
            else:
                if check:
                    if ((self.i + useX * self.side * (increment+1)) * 8 + (self.j + useY * self.side * (increment+1))) in check:
                        prevent_mate = True
                        valid_moves[checked + increment] = -1
                        attacking[checked + increment] = (self.i + useX * self.side * (increment+1)) * 8 + (self.j + useY * self.side * (increment+1))
                else:
                    valid_moves[checked + increment] = -1
                    attacking[checked + increment] = (self.i + useX * self.side * (increment+1)) * 8 + (self.j + useY * self.side * (increment+1))
        increment += 1

        if self.i + useX * self.side * increment == king.i and self.j + useY * self.side * increment == king.j:

            i = self.i + useX * self.side * (increment + 1)
            j = self.j + useY * self.side * (increment + 1)

            if self.valid_position(i, j):
                valid_moves[checked + increment] = -1
                attacking[checked + increment] = i * 8 + j

            new_check.append(self.i * 8 + self.j)

        for i in range(1, increment):
            if check:
                if ((self.i + useX * self.side * i) * 8 + (self.j + useY * self.side * i)) in check:
                    prevent_mate = True
                    valid_moves[checked + i - 1] = 1
                    attacking[checked + i - 1] = (self.i + useX * self.side * i) * 8 + (self.j + useY * self.side * i)
                    if new_check:
                        new_check.append((self.i + useX * self.side * i) * 8 + (self.j + useY * self.side * i))
            else:
                valid_moves[checked + i - 1] = 1
                attacking[checked + i - 1] = (self.i + useX * self.side * i) * 8 + (self.j + useY * self.side * i)
                if new_check:
                    new_check.append((self.i + useX * self.side * i) * 8 + (self.j + useY * self.side * i))

        if useX == -1 and useY == -1:
            if self.side == -1:
                checked += min(7 - self.i, 7 - self.j)
            else:
                checked += min(self.i, self.j)
        elif useX == -1 and useY == 1:
            if self.side == -1:
                checked += min(7 - self.i, self.j)
            else:
                checked += min(self.i, 7 - self.j)
        elif useX == 1 and useY == -1:
            if self.side == -1:
                checked += min(self.i, 7 - self.j)
            else:
                checked += min(7 - self.i, self.j)
        elif useX == 1 and useY == 1:
            if self.side == -1:
                checked += min(self.i, self.j)
            else:
                checked += min(7 - self.i, 7 - self.j)

        return valid_moves, checked, attacking, new_check, prevent_mate

    def valid_positions_public(self, board, check, king):
        valid_moves = [0] * 13
        attacking = ['x'] * 13
        checked = 0
        new_check = []
        prevent_mate = False

        # check upper left
        valid_moves, checked, attacking, nc, pm = self.check_side(valid_moves, -1, -1, checked, board, king, check, attacking)
        if nc:
            new_check = nc.copy()
        if pm:
            prevent_mate = True
        # check upper right
        valid_moves, checked, attacking, nc, pm = self.check_side(valid_moves, -1, 1, checked, board, king, check, attacking)
        if nc:
            new_check = nc.copy()
        if pm:
            prevent_mate = True
        # check lower left
        valid_moves, checked, attacking, nc, pm = self.check_side(valid_moves, 1, -1, checked, board, king, check, attacking)
        if nc:
            new_check = nc.copy()
        if pm:
            prevent_mate = True
        # check lower right
        valid_moves, checked, attacking, nc, pm = self.check_side(valid_moves, 1, 1, checked, board, king, check, attacking)
        if nc:
            new_check = nc.copy()
        if pm:
            prevent_mate = True

        return valid_moves, attacking, new_check, prevent_mate

    def valid_positions(self, board, check, king):
        self.valid_moves, self.attacking, new_check, prevent_mate = self.valid_positions_public(board, check, king)

        return new_check, prevent_mate

class Queen(Piece):
    def __init__(self, i, j, side, visualize):
        super().__init__(i, j, side, visualize)
        self.valid_moves = [0] * 14 + [0] * 13
        self.attacking = ['x'] * 14 + ['x'] * 13
        self.abs = 5
        self.show = 'Q'
        if self.visualize:
            self.white = pygame.image.load('icons/queen-w.svg').convert()
            self.black = pygame.image.load('icons/queen-b.svg').convert()

    def valid_positions(self, board, check, king):
        self.valid_moves = [0] * 14 + [0] * 13
        self.attacking = ['x'] * 14 + ['x'] * 13
        new_check = []
        prevent_mate = False
        
        rook = Rook(self.i, self.j, self.side, self.visualize)
        bishop = Bishop(self.i, self.j, self.side, self.visualize)

        self.valid_moves[:14], self.attacking[:14], nc, pm = rook.valid_positions_public(board, check, king)
        if nc:
            new_check.extend(nc)
        if pm:
            prevent_mate = True
        self.valid_moves[14:], self.attacking[14:], nc, pm = bishop.valid_positions_public(board, check, king)
        if nc:
            new_check.extend(nc)
        if pm:
            prevent_mate = True

        return new_check, prevent_mate

class King(Piece):
    def __init__(self, i, j, side, visualize):
        super().__init__(i, j, side, visualize)
        self.valid_moves = [0] * 8
        self.attacking = ['x'] * 8
        self.abs = 6
        self.show = 'K'
        if self.visualize:
            self.white = pygame.image.load('icons/king-w.svg').convert()
            self.black = pygame.image.load('icons/king-b.svg').convert()

    def valid_positions(self, board, pieces):
        self.valid_moves = [0] * 8
        self.attacking = ['x'] * 8

        possible = ['x'] * 8
        index = 0
        for i in range(-1, 2):
            for j in range(-1, 2):
                if i == 0 and j == 0:
                    continue

                if self.valid_position(self.i + self.side * i, self.j + self.side * j):
                        self.attacking[index] = (self.i + self.side * i) * 8 + (self.j + self.side * j)
                        if self.occupied(self.i + self.side * i, self.j + self.side * j, board, self.side) <= 0:
                            possible[index] = (self.i + self.side * i) * 8 + (self.j + self.side * j)
                        else:
                            possible[index] = -1 * ((self.i + self.side * i) * 8 + (self.j + self.side * j))
                index += 1

        for piece in pieces:
            if piece.side == self.side:
                continue
            else:
                if all(x == 'x' for x in possible):
                    break
                for pos in piece.attacking:
                    if pos != 'x':
                        if pos in possible:
                            possible[possible.index(pos)] = 'x'
                        elif (-1 * pos) in possible:
                            possible[possible.index(-1 * pos)] = 'x'

        for i in range(8):
            if possible[i] != 'x':
                if possible[i] >= 0:
                    self.valid_moves[i] = 1
                else:
                    self.valid_moves[i] = -1



            