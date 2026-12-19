"""Ресурсы: шрифты, спрайты Kenney и вспомогательная графика."""
import os
import math
import pygame

from config import *
import localization as L

ASSET_DIR = 'assets'
FONT_DIR = os.path.join(ASSET_DIR, 'fonts')

FONT_FILES = {
    ('ui', 'regular'): 'Inter-Regular.ttf',
    ('ui', 'medium'): 'Inter-Medium.ttf',
    ('ui', 'semibold'): 'Inter-SemiBold.ttf',
    ('ui', 'bold'): 'Inter-Bold.ttf',
    ('display', 'medium'): 'Rubik-Medium.ttf',
    ('display', 'bold'): 'Rubik-Bold.ttf',
    ('display', 'extrabold'): 'Rubik-ExtraBold.ttf',
}

_font_cache = {}
_sprite_cache = {}
_scaled_cache = {}
_glow_cache = {}


# ══════════════════════════════════════════════
#  Шрифты
# ══════════════════════════════════════════════
def font(size, weight='regular', family='ui'):
    """Получить шрифт. size — в пикселях."""
    key = (family, weight, int(size))
    if key not in _font_cache:
        fname = FONT_FILES.get((family, weight))
        if fname is None:
            fname = FONT_FILES[('ui', 'regular')]
        path = os.path.join(FONT_DIR, fname)
        try:
            _font_cache[key] = pygame.font.Font(path, int(size))
        except Exception:
            _font_cache[key] = pygame.font.SysFont('Arial', int(size))
    return _font_cache[key]


def text(surf, s, x, y, fnt, color, shadow=None, shadow_offset=(0, 1), align='left'):
    """Нарисовать текст с необязательной тенью. Возвращает rect."""
    img = fnt.render(str(s), True, color)
    rect = img.get_rect()
    if align == 'center':
        rect.centerx = x
    elif align == 'right':
        rect.right = x
    else:
        rect.x = x
    rect.y = y
    if shadow is not None:
        sh = fnt.render(str(s), True, shadow)
        surf.blit(sh, (rect.x + shadow_offset[0], rect.y + shadow_offset[1]))
    surf.blit(img, rect)
    return rect


def text_width(s, fnt):
    return fnt.size(str(s))[0]


# ══════════════════════════════════════════════
#  Спрайты Kenney
# ══════════════════════════════════════════════
_SPRITE_PATHS = {}
for _name in ['tree', 'treeDead', 'treeFrozen', 'treeLong', 'treeLongFrozen', 'treeLongOrange',
              'treeLongSnow', 'treeOrange', 'treePalm', 'treePine', 'treePineFrozen',
              'treePineOrange', 'treePineSnow', 'treeSmall_green1', 'treeSmall_green2',
              'treeSmall_green3', 'treeSmall_greenAlt1', 'treeSmall_greenAlt2',
              'treeSmall_greenAlt3', 'treeSmall_orange1', 'treeSmall_orange2',
              'treeSmall_orange3', 'treeSnow', 'bush1', 'bush2', 'bush3', 'bush4',
              'bushAlt1', 'bushAlt2', 'bushAlt3', 'bushAlt4', 'bushOrange1', 'bushOrange2',
              'bushOrange3', 'bushOrange4', 'cactus1', 'cactus2', 'cactus3', 'house1',
              'house2', 'houseAlt1', 'houseAlt2', 'houseSmall1', 'houseSmall2',
              'houseSmallAlt1', 'houseSmallAlt2', 'tower', 'towerAlt', 'towerSmall',
              'towerSmallAlt', 'castleSmall', 'castleWall', 'pyramid', 'fence', 'fenceIron',
              'cloud1', 'cloud2', 'cloud3', 'cloud4', 'cloud5', 'cloud6', 'cloud7', 'cloud8',
              'moon', 'moonFull', 'sun']:
    _SPRITE_PATHS[_name] = os.path.join(ASSET_DIR, 'kenney_background-elements-remastered',
                                        'PNG', 'Default', _name + '.png')

for _name in ['pig', 'rabbit', 'snake', 'parrot', 'penguin', 'panda', 'monkey', 'hippo',
              'giraffe', 'elephant']:
    _SPRITE_PATHS['animal_' + _name] = os.path.join(
        ASSET_DIR, 'kenney_animal-pack', 'PNG', 'Square', _name + '.png')

_BG_LAYERS = {
    'hills': 'hills.png',
    'hillsLarge': 'hillsLarge.png',
    'mountains': 'mountains.png',
    'cloudLayer1': 'cloudLayer1.png',
    'cloudLayer2': 'cloudLayer2.png',
    'cloudLayerB1': 'cloudLayerB1.png',
    'cloudLayerB2': 'cloudLayerB2.png',
    'groundLayer1': 'groundLayer1.png',
    'groundLayer2': 'groundLayer2.png',
}
for _name, _f in _BG_LAYERS.items():
    _SPRITE_PATHS['bg_' + _name] = os.path.join(
        ASSET_DIR, 'kenney_background-elements-remastered', 'Backgrounds', 'Elements', _f)


def has_sprite(name):
    return name in _SPRITE_PATHS


def raw_sprite(name):
    """Оригинальный спрайт (RGBA)."""
    if name not in _sprite_cache:
        path = _SPRITE_PATHS.get(name)
        img = None
        if path and os.path.exists(path):
            try:
                img = pygame.image.load(path).convert_alpha()
            except Exception:
                img = None
        if img is None:
            img = pygame.Surface((16, 16), pygame.SRCALPHA)
            pygame.draw.rect(img, (200, 120, 200), (0, 0, 16, 16))
        _sprite_cache[name] = img
    return _sprite_cache[name]


def sprite(name, height=None, flip=False, alpha=255):
    """Спрайт, отмасштабированный по высоте (с кэшем)."""
    key = (name, round(height) if height else None, flip, alpha)
    if key in _scaled_cache:
        return _scaled_cache[key]

    img = raw_sprite(name)
    if height:
        w, h = img.get_size()
        sc = float(height) / max(1, h)
        nw, nh = max(1, int(w * sc)), max(1, int(height))
        try:
            img = pygame.transform.smoothscale(img, (nw, nh))
        except Exception:
            img = pygame.transform.scale(img, (nw, nh))
    if flip:
        img = pygame.transform.flip(img, True, False)
    if alpha < 255:
        img = img.copy()
        img.set_alpha(alpha)
    _scaled_cache[key] = img
    return img


def clear_scaled_cache():
    _scaled_cache.clear()


# ══════════════════════════════════════════════
#  Графические помощники
# ══════════════════════════════════════════════
def lerp_color(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return (int(c1[0] + (c2[0] - c1[0]) * t),
            int(c1[1] + (c2[1] - c1[1]) * t),
            int(c1[2] + (c2[2] - c1[2]) * t))


def mix(*colors):
    """Среднее нескольких цветов. mix(a, b, 0.3) — тоже работает (как lerp)."""
    if len(colors) == 3 and isinstance(colors[2], float):
        return lerp_color(colors[0], colors[1], colors[2])
    n = len(colors)
    return (sum(c[0] for c in colors) // n,
            sum(c[1] for c in colors) // n,
            sum(c[2] for c in colors) // n)


def shade(color, k):
    """k > 1 — светлее, k < 1 — темнее (k может быть отрицательным множителем)."""
    if k >= 0:
        return (min(255, int(color[0] * k)), min(255, int(color[1] * k)),
                min(255, int(color[2] * k)))
    return (max(0, int(color[0] * -k)), max(0, int(color[1] * -k)),
            max(0, int(color[2] * -k)))


def with_alpha(color, alpha):
    return (color[0], color[1], color[2], max(0, min(255, int(alpha))))


def vertical_gradient(surface, rect, top_color, bottom_color):
    """Вертикальный градиент — рисуется линиями (кэшируется вызывающим)."""
    x, y, w, h = rect
    if h <= 0:
        return
    for i in range(h):
        t = i / max(1, h - 1)
        pygame.draw.line(surface, lerp_color(top_color, bottom_color, t),
                         (x, y + i), (x + w, y + i))


def rounded_panel(surface, rect, color, radius=10, border=None, border_width=1,
                  alpha=255, shadow=True):
    """Скруглённая панель с мягкой тенью."""
    rect = pygame.Rect(rect)
    if shadow:
        sh = pygame.Surface((rect.w + 24, rect.h + 24), pygame.SRCALPHA)
        pygame.draw.rect(sh, (0, 0, 0, 60), (12, 16, rect.w, rect.h), border_radius=radius + 2)
        surface.blit(sh, (rect.x - 12, rect.y - 12))
    panel = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
    pygame.draw.rect(panel, with_alpha(color, alpha), (0, 0, rect.w, rect.h), border_radius=radius)
    surface.blit(panel, rect.topleft)
    if border:
        pygame.draw.rect(surface, border, rect, border_width, border_radius=radius)
    return rect


def glass_panel(surface, rect, tint=(20, 27, 43), alpha=225, radius=12,
                border=(58, 72, 102)):
    """«Стеклянная» панель с тонкой подсветкой сверху."""
    rect = pygame.Rect(rect)
    sh = pygame.Surface((rect.w + 30, rect.h + 30), pygame.SRCALPHA)
    pygame.draw.rect(sh, (0, 0, 0, 80), (15, 18, rect.w, rect.h), border_radius=radius + 3)
    surface.blit(sh, (rect.x - 15, rect.y - 15))

    panel = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
    pygame.draw.rect(panel, with_alpha(tint, alpha), (0, 0, rect.w, rect.h), border_radius=radius)
    hi = pygame.Surface((rect.w, rect.h // 2), pygame.SRCALPHA)
    pygame.draw.rect(hi, (255, 255, 255, 14), (0, 0, rect.w, rect.h // 2),
                     border_radius=radius)
    panel.blit(hi, (0, 0))
    surface.blit(panel, rect.topleft)
    pygame.draw.rect(surface, border, rect, 1, border_radius=radius)
    return rect


def glow_surface(radius, color, alpha=120):
    """Мягкий радиальный свет. RGB уже умножен на яркость (для BLEND_RGB_ADD)."""
    key = (int(radius), tuple(color), int(alpha))
    if key in _glow_cache:
        return _glow_cache[key]
    r = max(2, int(radius))
    low = 56
    low_surf = pygame.Surface((low, low))
    low_surf.fill((0, 0, 0))
    k = alpha / 255.0
    for y in range(low):
        dy = (y + 0.5) / low * 2 - 1
        for x in range(low):
            dx = (x + 0.5) / low * 2 - 1
            d = math.sqrt(dx * dx + dy * dy)
            if d >= 1.0:
                continue
            a = (1.0 - d) ** 2.1 * k
            if a < 0.003:
                continue
            low_surf.set_at((x, y), (min(255, int(color[0] * a)),
                                     min(255, int(color[1] * a)),
                                     min(255, int(color[2] * a))))
    surf = pygame.transform.smoothscale(low_surf, (r * 2, r * 2))
    surf.set_colorkey((0, 0, 0))
    _glow_cache[key] = surf
    return surf


def draw_glow(surface, center, radius, color, alpha=120, additive=True):
    g = glow_surface(radius, color, alpha)
    if additive:
        surface.blit(g, (center[0] - radius, center[1] - radius),
                     special_flags=pygame.BLEND_RGB_ADD)
    else:
        surface.blit(g, (center[0] - radius, center[1] - radius))


def draw_progress_bar(surface, rect, ratio, color, bg=(28, 35, 52),
                      border=(58, 72, 102), radius=None, glow=True):
    rect = pygame.Rect(rect)
    if radius is None:
        radius = max(2, rect.h // 2)
    pygame.draw.rect(surface, bg, rect, border_radius=radius)
    ratio = max(0.0, min(1.0, ratio))
    if ratio > 0:
        w = max(2, int(rect.w * ratio))
        fill = pygame.Rect(rect.x, rect.y, w, rect.h)
        pygame.draw.rect(surface, color, fill, border_radius=radius)
        if glow and rect.h > 8:
            hi = pygame.Surface((w, max(1, rect.h // 3)), pygame.SRCALPHA)
            pygame.draw.rect(hi, (255, 255, 255, 46), (0, 0, w, max(1, rect.h // 3)),
                             border_radius=radius)
            surface.blit(hi, (rect.x, rect.y + 2))
    pygame.draw.rect(surface, border, rect, 1, border_radius=radius)


def draw_backdrop(surface, alpha=150, color=(6, 9, 16)):
    """Затемнение под модальными окнами."""
    ov = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    ov.fill(with_alpha(color, alpha))
    surface.blit(ov, (0, 0))


# ══════════════════════════════════════════════
#  Иконки (рисуются кодом — никаких эмодзи)
# ══════════════════════════════════════════════
def icon_coin(surface, center, r=8, color=UI_ACCENT):
    x, y = center
    pygame.draw.circle(surface, shade(color, 0.75), (x, y), r)
    pygame.draw.circle(surface, color, (x, y), r - 1)
    pygame.draw.circle(surface, shade(color, 1.25), (x, y), max(1, r // 3))


def icon_drop(surface, center, r=7, color=UI_ACCENT_2):
    x, y = center
    pts = [(x, y - r), (x + r * 0.85, y + r * 0.25), (x + r * 0.55, y + r * 0.9),
           (x - r * 0.55, y + r * 0.9), (x - r * 0.85, y + r * 0.25)]
    pygame.draw.polygon(surface, color, [(int(a), int(b)) for a, b in pts])


def icon_heat(surface, center, r=7, color=UI_WARN):
    x, y = center
    pts = [(x, y - r), (x + r, y + r * 0.6), (x - r, y + r * 0.6)]
    pygame.draw.polygon(surface, color, [(int(a), int(b)) for a, b in pts])
    pygame.draw.circle(surface, color, (x, int(y + r * 0.55)), int(r * 0.75))


def icon_box(surface, center, r=7, color=UI_WARN):
    x, y = center
    pygame.draw.rect(surface, color, (x - r, y - r, r * 2, r * 2), border_radius=2)
    pygame.draw.line(surface, shade(color, 0.7), (x - r, y), (x + r, y), 1)
    pygame.draw.line(surface, shade(color, 0.7), (x, y - r), (x, y + r), 1)


def icon_star(surface, center, r=7, color=UI_ACCENT):
    import math as _m
    x, y = center
    pts = []
    for i in range(10):
        ang = -_m.pi / 2 + i * _m.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + _m.cos(ang) * rr, y + _m.sin(ang) * rr))
    pygame.draw.polygon(surface, color, [(int(a), int(b)) for a, b in pts])


def icon_clock(surface, center, r=7, color=UI_TEXT_DIM):
    x, y = center
    pygame.draw.circle(surface, color, (x, y), r, 2)
    pygame.draw.line(surface, color, (x, y), (x, y - r + 3), 2)
    pygame.draw.line(surface, color, (x, y), (x + r - 4, y), 2)


def icon_train(surface, center, size=8, color=UI_TEXT):
    x, y = center
    pygame.draw.rect(surface, color, (x - size, y - size + 2, size * 2, size * 2 - 4),
                     border_radius=3)
    pygame.draw.circle(surface, color, (x - size // 2, y + size - 2), 2)
    pygame.draw.circle(surface, color, (x + size // 2, y + size - 2), 2)


def icon_cursor(surface, pos, color=UI_TEXT):
    """Простая стрелка курсора (если хочется свой)."""
    x, y = pos
    pts = [(x, y), (x, y + 16), (x + 4, y + 12), (x + 7, y + 18), (x + 10, y + 16),
           (x + 7, y + 10), (x + 12, y + 10)]
    pygame.draw.polygon(surface, color, pts)
    pygame.draw.polygon(surface, (20, 24, 34), pts, 1)
