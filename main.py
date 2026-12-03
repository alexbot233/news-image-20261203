import os
import struct
import zlib


# ---------------------------------------------------------------------------
# A 5x7 bitmap alphabet.  Every entry is seven rows of five cells; "1" is ink.
# The renderer trims unused side columns, so text is proportional rather than
# locked to a coarse monospace grid.
# ---------------------------------------------------------------------------
FONT_ROWS = {
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00110", "00110"),
    ",": ("00000", "00000", "00000", "00000", "00110", "00110", "00100"),
    ":": ("00000", "00110", "00110", "00000", "00110", "00110", "00000"),
    ";": ("00000", "00110", "00110", "00000", "00110", "00110", "00100"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "11110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "'": ("00100", "00100", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "10000", "11110", "00001", "00001", "11110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
}

GLYPH_BOUNDS = {}
GLYPH_ADVANCE = {}
for _ch, _rows in FONT_ROWS.items():
    _min_col = 5
    _max_col = -1
    for _row in _rows:
        for _col, _cell in enumerate(_row):
            if _cell == "1":
                if _col < _min_col:
                    _min_col = _col
                if _col > _max_col:
                    _max_col = _col
    if _max_col < 0:
        GLYPH_BOUNDS[_ch] = None
        GLYPH_ADVANCE[_ch] = 4
    else:
        GLYPH_BOUNDS[_ch] = (_min_col, _max_col)
        GLYPH_ADVANCE[_ch] = (_max_col - _min_col + 1) + 1


def text_width(text, scale):
    if not text:
        return 0
    total = 0
    for ch in text.upper():
        total += GLYPH_ADVANCE.get(ch, GLYPH_ADVANCE["?"])
    return total * scale - scale


# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
PAPER = (246, 241, 230)
CARD = (255, 253, 247)
INK = (24, 25, 28)
GRAY = (103, 99, 92)
WHITE = (255, 255, 255)
NAVY = (18, 35, 58)
GOLD = (225, 176, 65)
PALE_GOLD = (244, 208, 112)
RED = (162, 38, 47)
TICKER_BG = (17, 26, 35)
TICKER_RULE = (63, 73, 82)
TICKER_TEXT = (238, 231, 216)

REGION_STYLES = {
    "UNITED STATES": (29, 53, 87),
    "BUSINESS": (122, 31, 43),
    "EUROPE": (75, 46, 131),
    "ASIA": (11, 107, 92),
    "MIDDLE EAST": (138, 75, 18),
    "AMERICAS": (23, 107, 58),
}


def mix(a, b, amount, total=100):
    """Mix colour a with colour b; amount is a's weight."""
    return (
        (a[0] * amount + b[0] * (total - amount)) // total,
        (a[1] * amount + b[1] * (total - amount)) // total,
        (a[2] * amount + b[2] * (total - amount)) // total,
    )


# ---------------------------------------------------------------------------
# A tiny RGB canvas and drawing routines.
# ---------------------------------------------------------------------------
class Canvas:
    def __init__(self, width, height, background):
        self.w = width
        self.h = height
        self.data = bytearray(bytes(background) * (width * height))

    def set(self, x, y, colour):
        if x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        i = (y * self.w + x) * 3
        self.data[i] = colour[0]
        self.data[i + 1] = colour[1]
        self.data[i + 2] = colour[2]

    def rect(self, x, y, width, height, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + width)
        y1 = min(self.h, y + height)
        if x1 <= x0 or y1 <= y0:
            return
        span = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.data[i:i + (x1 - x0) * 3] = span

    def outline(self, x, y, width, height, thickness, colour):
        self.rect(x, y, width, thickness, colour)
        self.rect(x, y + height - thickness, width, thickness, colour)
        self.rect(x, y, thickness, height, colour)
        self.rect(x + width - thickness, y, thickness, height, colour)

    def circle(self, cx, cy, radius, colour):
        x0 = max(0, cx - radius)
        x1 = min(self.w - 1, cx + radius)
        y0 = max(0, cy - radius)
        y1 = min(self.h - 1, cy + radius)
        r2 = radius * radius
        for yy in range(y0, y1 + 1):
            dy = yy - cy
            for xx in range(x0, x1 + 1):
                dx = xx - cx
                if dx * dx + dy * dy <= r2:
                    self.set(xx, yy, colour)

    def circle_outline(self, cx, cy, radius, thickness, colour):
        outer = radius * radius
        inner = max(0, radius - thickness) * (radius - thickness)
        x0 = max(0, cx - radius)
        x1 = min(self.w - 1, cx + radius)
        y0 = max(0, cy - radius)
        y1 = min(self.h - 1, cy + radius)
        for yy in range(y0, y1 + 1):
            dy = yy - cy
            for xx in range(x0, x1 + 1):
                dx = xx - cx
                d2 = dx * dx + dy * dy
                if inner <= d2 <= outer:
                    self.set(xx, yy, colour)

    def line(self, x0, y0, x1, y1, thickness, colour):
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy))
        half = thickness // 2
        if steps == 0:
            self.rect(x0 - half, y0 - half, thickness, thickness, colour)
            return
        for i in range(steps + 1):
            x = x0 + (dx * i * 2 + (steps if dx >= 0 else -steps)) // (2 * steps)
            y = y0 + (dy * i * 2 + (steps if dy >= 0 else -steps)) // (2 * steps)
            self.rect(x - half, y - half, thickness, thickness, colour)

    def polygon(self, points, colour):
        if len(points) < 3:
            return
        ys = [p[1] for p in points]
        x_min = max(0, int(min(p[0] for p in points)) - 1)
        x_max = min(self.w - 1, int(max(p[0] for p in points)) + 1)
        y_min = max(0, int(min(ys)) - 1)
        y_max = min(self.h - 1, int(max(ys)) + 1)
        count = len(points)
        for yy in range(y_min, y_max + 1):
            sample = yy + 0.5
            crossings = []
            for i in range(count):
                ax, ay = points[i]
                bx, by = points[(i + 1) % count]
                if (ay <= sample < by) or (by <= sample < ay):
                    if by == ay:
                        continue
                    t = (sample - ay) / (by - ay)
                    crossings.append(ax + t * (bx - ax))
            if len(crossings) < 2:
                continue
            crossings.sort()
            for i in range(0, len(crossings) - 1, 2):
                xa = int(crossings[i] + 0.5)
                xb = int(crossings[i + 1] + 0.5)
                xa = max(x_min, xa)
                xb = min(x_max, xb)
                if xb > xa:
                    self.rect(xa, yy, xb - xa, 1, colour)

    def text(self, x, y, text, scale, colour):
        cursor = x
        for ch in text.upper():
            rows = FONT_ROWS.get(ch, FONT_ROWS["?"])
            bounds = GLYPH_BOUNDS.get(ch, GLYPH_BOUNDS["?"])
            if bounds is None:
                cursor += GLYPH_ADVANCE.get(ch, 4) * scale
                continue
            min_col, max_col = bounds
            for row_index, row in enumerate(rows):
                for col in range(min_col, max_col + 1):
                    if row[col] == "1":
                        self.rect(
                            cursor + (col - min_col) * scale,
                            y + row_index * scale,
                            scale,
                            scale,
                            colour,
                        )
            cursor += GLYPH_ADVANCE.get(ch, GLYPH_ADVANCE["?"]) * scale

    def text_center(self, cx, y, text, scale, colour):
        self.text(cx - text_width(text, scale) // 2, y, text, scale, colour)

    def text_right(self, right, y, text, scale, colour):
        self.text(right - text_width(text, scale), y, text, scale, colour)


# ---------------------------------------------------------------------------
# Flat pictograms, each drawn inside a 50x50 box.
# ---------------------------------------------------------------------------
def icon_briefcase(c, x, y, fg, light, gold):
    c.rect(x + 8, y + 19, 34, 23, fg)
    c.outline(x + 18, y + 12, 14, 9, 4, fg)
    c.rect(x + 8, y + 27, 34, 3, gold)
    c.rect(x + 22, y + 28, 6, 5, light)
    c.text_center(x + 25, y + 21, "$", 3, gold)


def icon_rifle(c, x, y, fg, light, gold):
    # Stock, receiver, barrel and a small muzzle flash.
    c.polygon([(x + 4, y + 31), (x + 20, y + 20), (x + 23, y + 25), (x + 11, y + 37)], fg)
    c.rect(x + 18, y + 19, 27, 4, fg)
    c.rect(x + 28, y + 23, 4, 6, fg)
    c.rect(x + 17, y + 29, 9, 3, fg)
    c.circle(x + 22, y + 35, 3, gold)
    c.polygon([(x + 45, y + 14), (x + 49, y + 21), (x + 45, y + 28)], gold)
    c.circle(x + 47, y + 21, 2, RED)


def icon_missile(c, x, y, fg, light, gold):
    c.polygon([(x + 18, y + 7), (x + 32, y + 7), (x + 25, y + 18)], fg)
    c.rect(x + 18, y + 17, 14, 19, fg)
    c.rect(x + 21, y + 21, 8, 3, light)
    c.polygon([(x + 18, y + 35), (x + 9, y + 45), (x + 18, y + 40)], fg)
    c.polygon([(x + 32, y + 35), (x + 41, y + 45), (x + 32, y + 40)], fg)
    c.polygon([(x + 20, y + 41), (x + 25, y + 49), (x + 30, y + 41)], gold)
    c.polygon([(x + 23, y + 43), (x + 25, y + 49), (x + 27, y + 43)], RED)


def icon_flags(c, x, y, fg, light, gold):
    # Two flags, standing side by side, for the summit.
    c.rect(x + 12, y + 9, 2, 34, fg)
    c.rect(x + 34, y + 8, 2, 35, fg)
    # Left flag: blue/white field with a red centre and gold star.
    c.rect(x + 14, y + 10, 14, 11, (63, 114, 170))
    c.rect(x + 14, y + 10, 14, 2, WHITE)
    c.rect(x + 14, y + 19, 14, 2, WHITE)
    c.rect(x + 16, y + 13, 10, 5, RED)
    c.circle(x + 21, y + 15, 2, gold)
    # Right flag: red field with gold stars.
    c.rect(x + 36, y + 9, 12, 11, RED)
    c.circle(x + 40, y + 12, 2, gold)
    c.circle(x + 44, y + 15, 1, gold)
    c.circle(x + 46, y + 12, 1, gold)


def icon_parliament(c, x, y, fg, light, gold):
    # Dome.
    c.circle(x + 25, y + 17, 10, fg)
    c.rect(x + 12, y + 17, 26, 8, light)
    c.rect(x + 8, y + 17, 34, 4, fg)
    c.rect(x + 24, y + 5, 2, 4, gold)
    c.circle(x + 25, y + 5, 2, gold)
    # Columns and steps.
    for i in range(5):
        c.rect(x + 10 + i * 7, y + 21, 4, 13, fg)
    c.rect(x + 7, y + 34, 36, 3, fg)
    c.rect(x + 4, y + 38, 42, 3, fg)
    c.rect(x + 2, y + 42, 46, 3, fg)


def icon_tanker(c, x, y, fg, light, gold):
    # Sea.
    c.line(x + 2, y + 44, x + 16, y + 40, 2, (66, 125, 165))
    c.line(x + 16, y + 40, x + 30, y + 44, 2, (66, 125, 165))
    c.line(x + 30, y + 44, x + 44, y + 40, 2, (66, 125, 165))
    c.line(x + 8, y + 47, x + 22, y + 44, 2, (66, 125, 165))
    c.line(x + 22, y + 44, x + 36, y + 47, 2, (66, 125, 165))
    # Hull and superstructure.
    c.polygon([(x + 7, y + 31), (x + 43, y + 31), (x + 38, y + 39), (x + 11, y + 39)], fg)
    c.rect(x + 31, y + 23, 7, 8, fg)
    c.rect(x + 13, y + 27, 16, 4, gold)
    c.rect(x + 35, y + 20, 2, 4, fg)
    # A burst of attack.
    c.polygon([(x + 40, y + 11), (x + 42, y + 16), (x + 47, y + 18), (x + 42, y + 20), (x + 40, y + 25), (x + 38, y + 20), (x + 33, y + 18), (x + 38, y + 16)], gold)
    c.circle(x + 40, y + 18, 2, RED)


def icon_un(c, x, y, fg, light, gold):
    un_blue = (45, 92, 145)
    un_light = (214, 228, 241)
    c.circle(x + 25, y + 24, 17, un_light)
    c.circle_outline(x + 25, y + 24, 17, 2, un_blue)
    c.line(x + 9, y + 24, x + 41, y + 24, 1, un_blue)
    c.line(x + 11, y + 18, x + 39, y + 18, 1, un_blue)
    c.line(x + 11, y + 30, x + 39, y + 30, 1, un_blue)
    c.line(x + 17, y + 10, x + 17, y + 38, 1, un_blue)
    c.line(x + 25, y + 8, x + 25, y + 40, 1, un_blue)
    c.line(x + 33, y + 10, x + 33, y + 38, 1, un_blue)
    # A clear centre plate keeps the UN lettering readable over the grid.
    c.rect(x + 13, y + 17, 24, 15, un_blue)
    c.text_center(x + 25, y + 18, "UN", 2, WHITE)
    # Olive branches.
    c.line(x + 9, y + 37, x + 14, y + 43, 2, gold)
    c.line(x + 14, y + 43, x + 22, y + 45, 2, gold)
    c.line(x + 41, y + 37, x + 36, y + 43, 2, gold)
    c.line(x + 36, y + 43, x + 28, y + 45, 2, gold)


def icon_trade(c, x, y, fg, light, gold):
    # Two arrows exchanging direction over a dashed border.
    for i in range(7):
        c.rect(x + 5 + i * 6, y + 23, 3, 1, fg)
    c.rect(x + 8, y + 17, 27, 4, gold)
    c.polygon([(x + 35, y + 11), (x + 46, y + 19), (x + 35, y + 27)], gold)
    c.rect(x + 16, y + 30, 27, 4, fg)
    c.polygon([(x + 16, y + 24), (x + 5, y + 32), (x + 16, y + 40)], fg)


def draw_icon(c, x, y, name, fg, light, gold):
    if name == "briefcase":
        icon_briefcase(c, x, y, fg, light, gold)
    elif name == "rifle":
        icon_rifle(c, x, y, fg, light, gold)
    elif name == "missile":
        icon_missile(c, x, y, fg, light, gold)
    elif name == "flags":
        icon_flags(c, x, y, fg, light, gold)
    elif name == "parliament":
        icon_parliament(c, x, y, fg, light, gold)
    elif name == "tanker":
        icon_tanker(c, x, y, fg, light, gold)
    elif name == "un":
        icon_un(c, x, y, fg, light, gold)
    elif name == "trade":
        icon_trade(c, x, y, fg, light, gold)


# ---------------------------------------------------------------------------
# Editorial content.  Only the masthead carries a date.
# ---------------------------------------------------------------------------
CARDS = [
    {
        "region": "UNITED STATES",
        "headline": ("FORT HOOD, TEXAS", "HASAN EXECUTED"),
        "label": ("FIRST US MILITARY FIRING", "SQUAD SINCE WORLD WAR TWO"),
        "sub": "NIDAL MALIK HASAN KILLED 13",
        "icon": "rifle",
    },
    {
        "region": "BUSINESS",
        "headline": ("WARREN BUFFETT", "DIES AT 96"),
        "label": ("ORACLE OF OMAHA LED", "BERKSHIRE HATHAWAY"),
        "sub": "WORLDWIDE OBITUARY COVERAGE",
        "icon": "briefcase",
    },
    {
        "region": "EUROPE",
        "headline": ("RUSSIA STRIKES", "UKRAINE"),
        "label": ("OVERNIGHT STRIKES KILL FIVE", "AND DAMAGE A MAJOR BRIDGE"),
        "sub": "ABOUT 40 MISSILES, NEARLY 100 DRONES",
        "icon": "missile",
    },
    {
        "region": "ASIA",
        "headline": ("KIM-CHINA", "SUMMIT ENDS"),
        "label": ("FIRST STATE VISIT TO CHINA", "CONCLUDES IN BEIJING"),
        "sub": "KIM JONG-UN; TWO-DAY TALKS",
        "icon": "flags",
    },
    {
        "region": "ASIA",
        "headline": ("INDIA PASSES", "PARLIAMENT BILL"),
        "label": ("LOK SABHA EXPANDS FROM 543", "TO AS MANY AS 850 SEATS"),
        "sub": "33% OF SEATS RESERVED FOR WOMEN",
        "icon": "parliament",
    },
    {
        "region": "MIDDLE EAST",
        "headline": ("IRAN TARGETS", "GULF TUGBOATS"),
        "label": ("ATTACKS WIDEN BEYOND TANKERS", "TUG FLEET KEEPING HORMUZ OPEN"),
        "sub": "TRUMP: NO DEAL; NEW STRIKES UNLIKELY",
        "icon": "tanker",
    },
    {
        "region": "MIDDLE EAST",
        "headline": ("UN FINDS ISRAEL", "WAR CRIMES"),
        "label": ("MURDER, FORCIBLE TRANSFER", "IN LEBANON; HEZBOLLAH CITED"),
        "sub": "HOUTHIS KILL DOZENS OF YEMENI TROOPS",
        "icon": "un",
    },
    {
        "region": "AMERICAS",
        "headline": ("US-MEXICO", "TRADE DEAL NEAR"),
        "label": ("TOP OFFICIALS NEAR INTERIM PACT", "AIM TO FINISH BEFORE G20"),
        "sub": "G20 SUMMIT LATER THIS MONTH",
        "icon": "trade",
    },
]

TICKER_LINES = (
    "ALSO: STORM FLOODS SOUTHERN CALIFORNIA; ONE SWEPT AWAY; ABOUT 23 CM RAIN IN 24 HOURS",
    "MALAYSIA DRUG BUST: 22 HELD | MAURITANIA BOAT: 100+ DEAD | MICHAEL CAINE DIES AT 93",
)
MARKET_LABEL = "MARKETS"
MARKET_LINE = "DJIA 51257 | S&P 500 7401 | GOLD 3686 | CRUDE OIL 87 | BTC 59185"


# ---------------------------------------------------------------------------
# Page composition
# ---------------------------------------------------------------------------
CARD_W = 486
CARD_H = 167
GRID_X = 20
GRID_Y = 180
GAP = 12


def draw_masthead(c):
    c.rect(20, 14, 984, 2, INK)
    c.rect(20, 18, 984, 1, RED)
    c.text_center(512, 26, "WORLD NEWS", 12, INK)

    c.rect(20, 118, 984, 46, NAVY)
    c.rect(20, 118, 984, 2, GOLD)
    c.rect(20, 162, 984, 2, GOLD)
    date = "3 DECEMBER 2026"
    date_x = 512 - text_width(date, 5) // 2
    c.text(date_x, 124, date, 5, PALE_GOLD)
    c.text(date_x + 1, 124, date, 5, PALE_GOLD)


def draw_card(c, x, y, card):
    region_colour = REGION_STYLES[card["region"]]
    light = mix(region_colour, WHITE, 17, 100)
    dark = mix(region_colour, INK, 72, 100)

    c.rect(x, y, CARD_W, CARD_H, CARD)
    c.outline(x, y, CARD_W, CARD_H, 2, INK)

    c.rect(x + 2, y + 2, CARD_W - 4, 24, region_colour)
    c.text(x + 10, y + 7, card["region"], 2, WHITE)

    for i, line in enumerate(card["headline"]):
        c.text(x + 10, y + 32 + i * 37, line, 5, INK)

    icon_box_x = x + 8
    icon_box_y = y + 108
    c.rect(icon_box_x, icon_box_y, 54, 54, light)
    c.outline(icon_box_x, icon_box_y, 54, 54, 1, mix(region_colour, WHITE, 55, 100))
    draw_icon(c, icon_box_x + 2, icon_box_y + 2, card["icon"], dark, light, GOLD)

    text_x = x + 72
    for i, line in enumerate(card["label"]):
        c.text(text_x, y + 108 + i * 16, line, 2, dark)
    c.text(text_x, y + 142, card["sub"], 2, GRAY)


def draw_ticker(c):
    x = 20
    y = 894
    width = 984
    height = 114
    c.rect(x, y, width, height, TICKER_BG)
    c.rect(x, y, width, 4, GOLD)
    c.rect(x + 10, y + 60, width - 20, 1, TICKER_RULE)

    for i, line in enumerate(TICKER_LINES):
        c.text(x + 20, y + 18 + i * 25, line, 2, TICKER_TEXT)

    market_y = y + 72
    c.text(x + 20, market_y, MARKET_LABEL, 2, PALE_GOLD)
    market_x = x + 20 + text_width(MARKET_LABEL, 2) + 20
    c.text(market_x, market_y, MARKET_LINE, 2, TICKER_TEXT)


def draw_page():
    c = Canvas(1024, 1024, PAPER)
    draw_masthead(c)
    for index, card in enumerate(CARDS):
        row = index // 2
        col = index % 2
        x = GRID_X + col * (CARD_W + GAP)
        y = GRID_Y + row * (CARD_H + GAP)
        draw_card(c, x, y, card)
    draw_ticker(c)
    return c


# ---------------------------------------------------------------------------
# PNG writer
# ---------------------------------------------------------------------------
def png_chunk(kind, payload):
    return (
        struct.pack(">I", len(payload))
        + kind
        + payload
        + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
    )


def write_png(path, width, height, rgb):
    stride = width * 3
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        start = y * stride
        raw.extend(rgb[start:start + stride])

    signature = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw), 9)
    png = signature + png_chunk(b"IHDR", ihdr) + png_chunk(b"IDAT", idat) + png_chunk(b"IEND", b"")
    with open(path, "wb") as handle:
        handle.write(png)


def main():
    out_dir = os.environ.get("OUT_DIR", "/output")
    if out_dir == "":
        out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    canvas = draw_page()
    write_png(os.path.join(out_dir, "entry.png"), canvas.w, canvas.h, canvas.data)


if __name__ == "__main__":
    main()
