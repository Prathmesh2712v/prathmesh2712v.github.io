"""Key layout shared by the 3D keyboards and the picture with their printed letters. Units: one key width."""
def _row(y, h, keys):
    x, out = 0, []
    for k in keys:
        w, main, sub = (k + ('',))[:3] if len(k) < 3 else k; out.append((x, y, w, h, main, sub)); x += w
    return out
_l = lambda s: [(1, c) for c in s]
MAIN = (_row(1, 1, [(1, '`', '~'), (1, '1', '!'), (1, '2', '@'), (1, '3', '#'), (1, '4', '$'), (1, '5', '%'), (1, '6', '^'), (1, '7', '&'), (1, '8', '*'), (1, '9', '('), (1, '0', ')'), (1, '-', '_'), (1, '=', '+'), (2, 'backspace')])
    + _row(2, 1, [(1.5, 'tab')] + _l('QWERTYUIOP') + [(1, '[', '{'), (1, ']', '}'), (1.5, '\\', '|')])
    + _row(3, 1, [(1.75, 'caps')] + _l('ASDFGHJKL') + [(1, ';', ':'), (1, "'", '"'), (2.25, 'enter')])
    + _row(4, 1, [(2.25, 'shift')] + _l('ZXCVBNM') + [(1, ',', '<'), (1, '.', '>'), (1, '/', '?'), (2.75, 'shift')]))
FN = _row(0, 1, [(15 / 14, k) for k in ['esc'] + [f'F{i}' for i in range(1, 13)] + ['del']])
LAPTOP = FN + MAIN + _row(5, 1, [(1, 'fn'), (1, 'ctrl'), (1, 'win'), (1.25, 'alt'), (5.75, ''), (1, 'alt'), (1, 'ctrl')]) + [(12, 5.5, 1, .5, '\u25c0', ''), (13, 5, 1, .5, '\u25b2', ''), (13, 5.5, 1, .5, '\u25bc', ''), (14, 5.5, 1, .5, '\u25b6', '')]
LAPTOP_SIZE = (15, 6)
_nav = [(15.4 + i, 1, 1, 1, t, '') for i, t in enumerate(('ins', 'home', 'pgup'))] + [(15.4 + i, 2, 1, 1, t, '') for i, t in enumerate(('del', 'end', 'pgdn'))] + [(15.4 + i, 0, 1, 1, t, '') for i, t in enumerate(('prt', 'scr', 'pau'))] + [(16.4, 4, 1, 1, '\u25b2', ''), (15.4, 5, 1, 1, '\u25c0', ''), (16.4, 5, 1, 1, '\u25bc', ''), (17.4, 5, 1, 1, '\u25b6', '')]
DESKTOP = FN + MAIN + _row(5, 1, [(1.25, 'ctrl'), (1.25, 'win'), (1.25, 'alt'), (6.25, ''), (1.25, 'alt'), (1.25, 'fn'), (1.25, 'menu'), (1.25, 'ctrl')]) + _nav
DESKTOP_SIZE = (18.4, 6)
