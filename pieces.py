class Piece:
    def __init__(self, i, j, side):
        self.i = i
        self.j = j
        self.side = side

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
    def __init__(self, i, j, side):
        super().__init__(i, j, side)
        self.valid_moves = [0] * 4
        self.attacking = ['x'] * 4
        self.abs = 1
        self.show = 'P'

    def valid_positions(self, board, check, king):
        self.valid_moves = [0] * 4

        if not check:
            for i in range(3):
                if self.valid_position(self.i-self.side*1, self.j+self.side*(-1+i)):
                    self.valid_moves[i] = -1
            if self.valid_moves[0] and self.occupied(self.i-self.side*1, self.j-self.side*1, board, self.side) == -1:
                self.valid_moves[0] = 1
            if self.valid_moves[1] and self.occupied(self.i-self.side*1, self.j, board, self.side) == 0:
                self.valid_moves[1] = 1
            if self.valid_moves[2] and self.occupied(self.i-self.side*1, self.j+self.side*1, board, self.side) == -1:
                self.valid_moves[2] = 1

            if (self.i == 1 and self.side == -1) or (self.i == 6 and self.side == 1):
                self.valid_moves[3] = -1
                if self.occupied(self.i-self.side*1, self.j, board, self.side) == 0 and self.occupied(self.i-self.side*2, self.j, board, self.side) == 0:
                    self.valid_moves[3] = 1

        else:
            for i in range(3):
                if self.valid_position(self.i-self.side*1, self.j+self.side*(-1+i)):
                    self.valid_moves[i] = -1
            if self.valid_moves[0] and self.occupied(self.i-self.side*1, self.j-self.side*1, board, self.side) == -1 and ((self.i-self.side*1) * 8 + (self.j-(self.side * 1))) in check:
                self.valid_moves[0] = 1
            if self.valid_moves[1] and self.occupied(self.i-self.side*1, self.j, board, self.side) == 0 and ((self.i-self.side*1) * 8 + self.j) in check:
                self.valid_moves[1] = 1
            if self.valid_moves[2] and self.occupied(self.i-self.side*1, self.j+self.side*1, board, self.side) == -1 and ((self.i-self.side*1) * 8 + (self.j+(self.side * 1))) in check:
                self.valid_moves[2] = 1

            if (self.i == 1 and self.side == -1) or (self.i == 6 and self.side == 1):
                self.valid_moves[3] = -1
                if self.occupied(self.i-self.side*1, self.j, board, self.side) == 0 and self.occupied(self.i-self.side*2, self.j, board, self.side) == 0 and ((self.i-self.side*2) * 8 + self.j) in check:
                    self.valid_moves[3] = 1

    def calc_attacking(self, pieces):
        self.attacking = ['x'] * 4

        position = self.i * 8 + self.j
        for i in range(-1, 2):
            if self.valid_moves[i+1] == 1:
                self.attacking[i+1] = position - self.side*(8 + i)
            elif self.valid_moves[i+1] == -1:
                self.attacking[i+1] = -1 * (position - self.side*(8 + i))
        if self.valid_moves[3] == 1:
            self.attacking[3] = position - self.side*16
        elif self.valid_moves[3] == -1:
            self.attacking[3] = -1 * (position - self.side*16)

        check = []
        if self.side == -1:
            if (pieces[-1].i * 8 + pieces[-1].j) in [self.attacking[0], self.attacking[2]]:
                check.append(self.i * 8 + self.j)
        else:
            if ((pieces[-2].i) * 8 + (pieces[-2].j)) in [self.attacking[0], self.attacking[2]]:
                check.append(self.i * 8 + self.j)    

        return check

class Rook(Piece):
    def __init__(self, i, j, side):
        super().__init__(i, j, side)
        self.valid_moves = [0] * 14
        self.attacking = ['x'] * 14
        self.abs = 2
        self.show = 'R'

    def check_side(self, valid_moves, useX, useY, checked, board, king, check):
        if checked == len(self.valid_moves):
            return valid_moves, checked
        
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
                        valid_moves[checked + increment - 1] = 1
                else:
                    valid_moves[checked + increment - 1] = 1
            else:
                if check:
                    if ((self.i + useX * self.side * increment) * 8 + (self.j + useY * self.side * increment)) in check:
                        valid_moves[checked + increment - 1] = -1
                else:
                    valid_moves[checked + increment -1] = -1
        if self.valid_position(self.i + useX * self.side * (increment + 1),  self.j + useY * self.side * (increment + 1)):
            if self.i + useX * self.side * increment == king.i and  self.j + useY * self.side * increment == king.j:
                valid_moves[checked + increment] = -1        
        if useX:              
            for i in range(self.i - useX * self.side * increment, self.i, -1 * useX * self.side):      
                if check:
                    if ((self.i - self.side * increment) * 8 + self.j) in check:
                        valid_moves[checked + i] = 1
                else:
                    valid_moves[checked + i] = 1                    
            if useX == -1:
                if self.side == 1:
                    checked += self.i
                else:
                    checked += 7 - self.i
            else:
                if self.side == 1:
                    checked += 7 - self.i
                else:
                    checkde += self.i

        elif useY:              
            for i in range(self.j - useY * self.side * increment, self.j, -1 * useY * self.side):
                if check:
                    if (self.i * 8 + (self.j - self.side * increment)) in check:
                        valid_moves[checked + i] = 1
                else:
                    valid_moves[checked + i] = 1
            if useY == -1:
                if self.side == 1:
                    checked += self.j
                else:
                    checked += 7 - self.j
            else:
                if self.side == 1:
                    checked += 7 - self.j
                else:
                    checked += self.j                

        return valid_moves, checked

    def valid_positions_public(self, board, check, king):
        valid_moves = [0] * 14
        checked = 0
        # check above
        valid_moves, checked = self.check_side(valid_moves, -1, 0, checked, board, king, check)
        # check left
        valid_moves, checked = self.check_side(valid_moves, 0, -1, checked, board, king, check)
        # check right
        valid_moves, checked = self.check_side(valid_moves, 0, 1, checked, board, king, check)
        # check below
        valid_moves, checked = self.check_side(valid_moves, 1, 0, checked, board, king, check)

        print(self)
        print(valid_moves)

        return valid_moves

    def valid_positions(self, board, check, king):
        self.valid_moves = self.valid_positions_public(board, check, king)

    def calc_attacking_public(self, valid_moves, pieces):
        attacking = ['x'] * 14

        if self.side == -1:
            mod_i = 7 - self.i
            mod_j = 7 - self.j

            king_i = 7 - pieces[-1].i
            king_j = 7 - pieces[-1].j
        else:
            mod_i = self.i
            mod_j = self.j

            king_i = pieces[-2].i
            king_j = pieces[-2].j

        checkAL = []
        checkB = []
        checkR = []
        king_found = [False] * 4
        check_king_found = [True] * 4

        for i in range(8):
            # calculate vertical
            if i == king_i and mod_j == king_j:
                if i < mod_i and check_king_found[0]:
                    king_found[0] = True
                elif check_king_found[3]:
                    king_found[3] = True

            if mod_i == king_i and i == king_j:
                if i < mod_j and check_king_found[1]:
                    king_found[1] = True
                elif check_king_found[2]:
                    king_found[2] = True

            if i < mod_i:
                if valid_moves[i] == 1:
                    attacking[i] = i * 8 + mod_j
                    if king_found[0] and i != king_i:
                        checkAL.append(i * 8 + mod_j)
                elif valid_moves[i] == -1:
                    attacking[i] = -1 * (i * 8 + mod_j)
                if valid_moves[i] != 1:
                    check_king_found[0] = False
            if i > mod_i:
                if valid_moves[i-1+7] == 1:                 
                    attacking[i-1+7] = i * 8 + mod_j
                    if not king_found[3]:
                        checkB.append(i * 8 + mod_j)
                elif valid_moves[i-1+7] == -1:
                    attacking[i-1+7] = -1 * (i * 8 + mod_j)
                if valid_moves[i-1+7] != 1:
                    check_king_found[3] = False

            # calculate horizontal
            if i < mod_j:
                if valid_moves[i+mod_i] == 1:
                    attacking[i+mod_i] = mod_i * 8 + i
                    if king_found[1] and i != king_j:
                        checkAL.append(mod_i * 8 + i)
                elif valid_moves[i+mod_i] == -1:
                    attacking[i+mod_i] = -1 * (mod_i * 8 + i)
                if valid_moves[i+mod_i] != 1:
                    check_king_found[1] = False
            if i > mod_j:
                if valid_moves[i+mod_i-1] == 1:
                    attacking[i+mod_i-1] = mod_i * 8 + i
                    if not king_found[2]:
                        checkR.append(mod_i * 8 + i)
                elif valid_moves[i+mod_i-1] == -1:
                    attacking[i+mod_i-1] = -1 * (mod_i * 8 + i)
                if valid_moves[i+mod_i-1] != 1:
                    check_king_found[2] = False

        if king_found[0] or king_found[1]:
            check = checkAL.copy()
        elif king_found[2]:
            check = checkR.copy()
        elif king_found[3]:
            check = checkB.copy()
        else:
            check = []

        return attacking, check

    def calc_attacking(self, pieces):
        self.attacking, check = self.calc_attacking_public(self.valid_moves, pieces)

        return check

class Knight(Piece):
    def __init__(self, i, j, side):
        super().__init__(i, j, side)
        self.valid_moves = [0] * 8
        self.attacking = ['x'] * 8
        self.abs = 3
        self.show = 'H'

    def valid_positions(self, board, check, king):
        self.valid_moves = [0] * 8

        possible_moves = [[self.i-(self.side * 2), self.j-(self.side * 1)], [self.i-(self.side * 2), self.j+(self.side * 1)], [self.i-(self.side * 1), self.j-(self.side * 2)], [self.i-(self.side * 1), self.j+(self.side * 2)], [self.i+(self.side * 1), self.j-(self.side * 2)], [self.i+(self.side * 1), self.j+(self.side * 2)], [self.i+(self.side * 2), self.j-(self.side * 1)], [self.i+(self.side * 2), self.j+(self.side * 1)]]

        if not check:
            for i in range(8):
                if self.valid_position(possible_moves[i][0], possible_moves[i][1]):
                    self.valid_moves[i] = -1
                    if self.occupied(possible_moves[i][0], possible_moves[i][1], board, self.side) <= 0:
                        if check:
                            if (possible_moves[i][0] * 8 + possible_moves[i][1]) in check:
                                self.valid_moves[i] = 1
                        else:
                            self.valid_moves[i] = 1
            
    def calc_attacking(self, pieces):
        self.attacking = ['x'] * 8

        if self.side == -1:
            king_i = pieces[-1].i
            king_j = pieces[-1].j
        else:
            king_i = pieces[-2].i
            king_j = pieces[-2].j

        possible_moves = [[self.i-(self.side * 2), self.j-(self.side * 1)], [self.i-(self.side * 2), self.j+(self.side * 1)], [self.i-(self.side * 1), self.j-(self.side * 2)], [self.i-(self.side * 1), self.j+(self.side * 2)], [self.i+(self.side * 1), self.j-(self.side * 2)], [self.i+(self.side * 1), self.j+(self.side * 2)], [self.i+(self.side * 2), self.j-(self.side * 1)], [self.i+(self.side * 2), self.j+(self.side * 1)]]

        check = []
        for i in range(8):
            if self.valid_moves[i] == 1:
                self.attacking[i] = possible_moves[i][0] * 8 + possible_moves[i][1]
                if king_i == possible_moves[i][0] and king_j == possible_moves[i][1]:
                    check.append(self.i * 8 + self.j)
            elif self.valid_moves[i] == -1:
                self.attacking[i] = -1 * (possible_moves[i][0] * 8 + possible_moves[i][1])

        return check

class Bishop(Piece):
    def __init__(self, i, j, side):
        super().__init__(i, j, side)
        self.valid_moves = [0] * 13
        self.attacking = ['x'] * 13
        self.abs = 4
        self.show = 'B'

    def check_side(self, valid_moves, useX, useY, checked, board, king, check):
        increment = 0
        # check 
        occ = self.occupied(self.i + useX * self.side * (increment+1), self.j + useY * self.side * (increment+1), board, self.side)
        while self.valid_position(self.i + useX * self.side * (increment+1), self.j + useY * self.side * (increment+1)) and occ == 0:
            increment += 1
            occ = self.occupied(self.i + useX * self.side * (increment+1), self.j + useY * self.side * (increment+1), board, self.side)
        if self.valid_position(self.i + useX * self.side * (increment+1), self.j + useY * self.side * (increment+1)):
            if occ == -1:
                if check:
                    if ((self.i + useX * self.side * (increment+1)) * 8 + (useY * self.side * (increment+1))) in check:
                        valid_moves[checked + increment] = 1
                else:
                    valid_moves[checked + increment] = 1
            else:
                if check:
                    if ((self.i + useX * self.side * (increment+1)) * 8 + (useY * self.side * (increment+1))) in check:
                        valid_moves[checked + increment] = -1
                else:
                    valid_moves[checked + increment] = -1
        increment += 1
        if self.valid_position(self.i + useX * self.side * (increment+1), self.j + useY * self.side * (increment+1)):
            if self.i + useX * self.side * increment == king.i and self.j + useY * self.side * increment == king.j:
                valid_moves[increment+1] = -1
        increment -= 1
        for i in range(increment):
            if check:
                if ((self.i + useX * self.side * i) * 8 + (useY * self.side * i)) in check:
                    valid_moves[checked + i] = 1
            else:
                valid_moves[checked + i] = 1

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

        return valid_moves, checked

    def valid_positions_public(self, board, check, king):
        valid_moves = [0] * 13
        increment = 0
        checked = 0

        # check upper left
        valid_moves, checked = self.check_side(valid_moves, -1, -1, checked, board, king, check)
        # check upper right
        valid_moves, checked = self.check_side(valid_moves, -1, 1, checked, board, king, check)
        # check lower left
        valid_moves, checked = self.check_side(valid_moves, 1, -1, checked, board, king, check)
        # check lower right
        valid_moves, checked = self.check_side(valid_moves, 1, 1, checked, board, king, check)

        return valid_moves

    def valid_positions(self, board, check, king):
        self.valid_moves = self.valid_positions_public(board, check, king)

    def calc_attacking_public(self, valid_moves, pieces):
        attacking = ['x'] * 13

        if self.side == -1:
            mod_i = 7 - self.i
            mod_j = 7 - self.j

            king_i = 7 - pieces[-1].i
            king_j = 7 - pieces[-1].j
        else:
            mod_i = self.i
            mod_j = self.j

            king_i = pieces[-2].i
            king_j = pieces[-2].j

        checkUL = []
        checkUR = []
        checkBL = []
        checkBR = []
        check_king_found = [True] * 4
        king_found = [False] * 4

        ul = min(mod_i, mod_j)
        ur = min(mod_i, 7-mod_j)
        bl = min(7-mod_i, mod_j)
        br = min(7-mod_i, 7-mod_j)

        for i in range(7):
            if mod_i-i-1 == king_i:
                if mod_j-i-1 == king_j and check_king_found[0]:
                    king_found[0] = True
                elif mod_j+i+1 == king_j and check_king_found[1]:
                    king_found[1] = True
            elif mod_i+i+1 == king_i:
                if mod_j-i-1 == king_j and check_king_found[2]:
                    king_found[2] = True
                elif mod_j+i+1 == king_j and check_king_found[3]:
                    king_found[3] = True

            # calculate upper left
            if i < ul:
                if valid_moves[i] == 1:
                    attacking[i] = (mod_i-i-1) * 8 + (mod_j-i-1)
                    if not king_found[0]:
                        checkUL.append((mod_i-i-1) * 8 + (mod_j-i-1))
                elif valid_moves[i] == -1:
                    attacking[i] = -1 * ((mod_i-i-1) * 8 + (mod_j-i-1))
                if valid_moves[i] != 1:
                    check_king_found[0] = False
            # calculate upper right
            if i < ur:
                if valid_moves[i+ul] == 1:
                    attacking[i+ul] = (mod_i-i-1) * 8 + (mod_j+i+1)
                    if not king_found[1]:
                        checkUR.append((mod_i-i-1) * 8 + (mod_j+i+1))
                elif valid_moves[i+ul] == -1:
                    attacking[i+ul] = -1 * ((mod_i-i-1) * 8 + (mod_j+i+1))
                if valid_moves[i+ul] != 1:
                    check_king_found[1] = False
            # calculate bottom left
            if i < bl:
                if valid_moves[i+ul+ur] == 1:
                    attacking[i+ul+ur] = (mod_i+i+1) * 8 + (mod_j-i-1)
                    if not king_found[2]:
                        checkBL.append((mod_i+i+1) * 8 + (mod_j-i-1))
                elif valid_moves[i+ul+ur] == -1:
                    attacking[i+ul+ur] = -1 * ((mod_i+i+1) * 8 + (mod_j-i-1))
                if valid_moves[i+ul+ur] != 1:
                    check_king_found[2] = False
            # calculate bottom right
            if i < br:
                if valid_moves[i+ul+ur+bl] == 1:
                    attacking[i+ul+ur+bl] = (mod_i+i+1) * 8 + (mod_j+i+1)
                    if not king_found[3]:
                        checkBR.append((mod_i+i+1) * 8 + (mod_j+i+1))
                elif valid_moves[i+ul+ur+bl] == -1:
                    attacking[i+ul+ur+bl] = -1 * ((mod_i+i+1) * 8 + (mod_j+i+1))
                if valid_moves[i+ul+ur+bl] != 1:
                    check_king_found[3] = False

        if king_found[0]:
            check = checkUL.copy()
        elif king_found[1]:
            check = checkUR.copy()
        elif king_found[2]:
            check = checkBL.copy()
        elif king_found[3]:
            check = checkBR.copy()
        else:
            check = []
        if True in king_found:
            check.append(mod_i * 8 + mod_j)

        return attacking, check

    def calc_attacking(self, pieces):
        self.attacking, check = self.calc_attacking_public(self.valid_moves, pieces)

        return check

class Queen(Piece):
    def __init__(self, i, j, side):
        super().__init__(i, j, side)
        self.valid_moves = [0] * 14 + [0] * 13
        self.attacking = ['x'] * 14 + ['x'] * 13
        self.abs = 5
        self.show = 'Q'

    def valid_positions(self, board, check, king):
        self.valid_moves = [0] * 14 + [0] * 13
        
        rook = Rook(self.i, self.j, self.side)
        bishop = Bishop(self.i, self.j, self.side)
        self.valid_moves[:14] = rook.valid_positions_public(board, check, king)
        self.valid_moves[14:] = bishop.valid_positions_public(board, check, king)

    def calc_attacking(self, pieces):
        self.attacking = ['x'] * 14 + ['x'] * 13

        rook = Rook(self.i, self.j, self.side)
        bishop = Bishop(self.i, self.j, self.side)
        self.attacking[:14], checkR = rook.calc_attacking_public(self.valid_moves[:14], pieces)
        self.attacking[14:], checkB = bishop.calc_attacking_public(self.valid_moves[14:], pieces)

        check = checkR.copy()
        check.extend(checkB)
        return check

class King(Piece):
    def __init__(self, i, j, side):
        super().__init__(i, j, side)
        self.valid_moves = [0] * 8
        self.attacking = ['x'] * 8
        self.abs = 6
        self.show = 'K'

    def valid_positions(self, board, pieces):
        self.valid_moves = [0] * 8

        possible = ['x'] * 8
        index = 0
        for i in range(-1, 2):
            for j in range(-1, 2):
                if i == 0 and j == 0:
                    continue

                if self.valid_position(self.i + self.side * i, self.j + self.side * j):
                        if self.occupied(self.i + self.side * i, self.j + self.side * j, board, self.side) <= 0:
                            possible[index] = (self.i + self.side * i) * 8 + (self.j + self.side * j)
                        elif self.occupied(self.i + self.side * i, self.j + self.side * j, board, self.side) > 0:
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

    def calc_attacking(self, board):
        self.attacking = ['x'] * 8
        index = 0
        for i in range(-1, 2):
            for j in range(-1, 2):
                if i == 0 and j == 0:
                    continue
                else:
                    if self.valid_moves[index] >= 0:
                        self.attacking[index] = (self.i + self.side * i) * 8 + (self.j + self.side * j) 
                    elif self.valid_moves[index] < 0:
                        self.attacking[index] = -1 * ((self.i + self.side * i) * 8 + (self.j + self.side * j))
                    index += 1

            