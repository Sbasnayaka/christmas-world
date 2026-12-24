import json
import math
import random
import traceback
from pyscript import document, window
from pyscript.ffi import create_proxy, is_none

# --- Edit your personal greeting here ---
TITLE_TEXT = "Merry Christmas, My Best Friend"
SUBTITLE_TEXT = "A little winter universe made of Python & math"
# Swap to '"Mountains of Christmas", Georgia, serif' for a playful storybook vibe
TITLE_FONT = '"Great Vibes", "Mountains of Christmas", Georgia, serif'
STORAGE_KEY = "py_math_xmas_wishes_v1"

TWO_PI = 2.0 * math.pi
GOLDEN_ANGLE = math.pi * (3.0 - math.sqrt(5.0))

_proxies = []


def keep_proxy(fn):
    p = create_proxy(fn)
    _proxies.append(p)
    return p


def remove_boot_msg():
    try:
        el = document.getElementById("boot-msg")
        if not is_none(el):
            el.remove()
    except Exception:
        pass


def show_error(msg):
    remove_boot_msg()
    try:
        el = document.getElementById("py-fatal-err")
        if is_none(el):
            el = document.createElement("pre")
            el.id = "py-fatal-err"
            el.style.position = "fixed"
            el.style.left = "12px"
            el.style.top = "12px"
            el.style.right = "12px"
            el.style.zIndex = "999"
            el.style.padding = "12px"
            el.style.color = "#ffd2d2"
            el.style.background = "rgba(70,8,20,0.92)"
            el.style.whiteSpace = "pre-wrap"
            el.style.fontFamily = "monospace"
            el.style.fontSize = "13px"
            document.body.appendChild(el)
        el.textContent = "Python error:\n" + str(msg)
    except Exception:
        pass


def rand(a, b):
    return a + (b - a) * random.random()


def clamp(val, lo, hi):
    if val < lo:
        return lo
    if val > hi:
        return hi
    return val


def load_christmas_fonts():
    """Inject festive Google Fonts from Python so index.html stays untouched."""
    try:
        if is_none(document.getElementById("xmas-fonts-link")):
            link = document.createElement("link")
            link.id = "xmas-fonts-link"
            link.rel = "stylesheet"
            link.href = (
                "https://fonts.googleapis.com/css2?"
                "family=Great+Vibes&family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500"
                "&family=Mountains+of+Christmas:wght@700&display=swap"
            )
            document.head.appendChild(link)
        if not is_none(document.fonts):
            document.fonts.load('48px "Great Vibes"')
            document.fonts.load('700 48px "Mountains of Christmas"')
            document.fonts.load('600 18px "Cormorant Garamond"')
    except Exception:
        pass


def main():
    load_christmas_fonts()

    # --- Full-screen canvas setup ---
    document.body.style.margin = "0"
    document.body.style.padding = "0"
    document.body.style.overflow = "hidden"
    document.body.style.background = "#02040e"
    document.body.style.userSelect = "none"

    canvas = document.createElement("canvas")
    canvas.style.position = "fixed"
    canvas.style.left = "0"
    canvas.style.top = "0"
    canvas.style.width = "100vw"
    canvas.style.height = "100vh"
    canvas.style.display = "block"
    canvas.style.cursor = "pointer"
    canvas.style.touchAction = "none"
    document.body.appendChild(canvas)

    ctx = canvas.getContext("2d")
    bg_canvas = document.createElement("canvas")
    bg_ctx = bg_canvas.getContext("2d")

    view = {"W": 1280.0, "H": 720.0, "dpr": 1.0}

    def draw_round_rect(c, x, y, w, h, r):
        r = min(r, w * 0.5, h * 0.5)
        c.beginPath()
        c.moveTo(x + r, y)
        c.lineTo(x + w - r, y)
        c.quadraticCurveTo(x + w, y, x + w, y + r)
        c.lineTo(x + w, y + h - r)
        c.quadraticCurveTo(x + w, y + h, x + w - r, y + h)
        c.lineTo(x + r, y + h)
        c.quadraticCurveTo(x, y + h, x, y + h - r)
        c.lineTo(x, y + r)
        c.quadraticCurveTo(x, y, x + r, y)
        c.closePath()

    def build_background():
        """Pre-render twilight nebula sky, moonlit halo, snow-capped mountains, and pine ridge."""
        W, H, dpr = view["W"], view["H"], view["dpr"]
        bg_canvas.width = int(W * dpr)
        bg_canvas.height = int(H * dpr)
        bg_ctx.setTransform(dpr, 0, 0, dpr, 0, 0)

        # 1. Deep sapphire-to-glacier night sky gradient
        sky = bg_ctx.createLinearGradient(0.0, 0.0, 0.0, H)
        sky.addColorStop(0.0, "#02040e")
        sky.addColorStop(0.28, "#050e26")
        sky.addColorStop(0.56, "#0b2042")
        sky.addColorStop(0.76, "#14335b")
        sky.addColorStop(0.90, "#0e223f")
        sky.addColorStop(1.0, "#060e20")
        bg_ctx.fillStyle = sky
        bg_ctx.fillRect(0.0, 0.0, W, H)

        # 2. Soft cosmic nebula washes
        nebulae = [
            (W * 0.24, H * 0.24, max(W, H) * 0.36, "rgba(62, 196, 175, 0.09)"),
            (W * 0.72, H * 0.22, max(W, H) * 0.34, "rgba(130, 95, 225, 0.11)"),
            (W * 0.48, H * 0.42, max(W, H) * 0.32, "rgba(255, 190, 120, 0.045)"),
            (W * 0.48, H * 0.72, max(W, H) * 0.46, "rgba(105, 195, 255, 0.09)"),
        ]
        for nx, ny, nr, col in nebulae:
            ng = bg_ctx.createRadialGradient(nx, ny, 0.0, nx, ny, nr)
            ng.addColorStop(0.0, col)
            ng.addColorStop(1.0, "rgba(0,0,0,0.0)")
            bg_ctx.fillStyle = ng
            bg_ctx.fillRect(0.0, 0.0, W, H)

        # 3. Winter Moon with ice-ring corona, diagonal rays & craters
        mx, my = W * 0.81, H * 0.18
        mr = clamp(min(W, H) * 0.048, 22.0, 46.0)

        outer_halo = bg_ctx.createRadialGradient(mx, my, mr * 0.4, mx, my, mr * 5.4)
        outer_halo.addColorStop(0.0, "rgba(255, 248, 224, 0.50)")
        outer_halo.addColorStop(0.24, "rgba(218, 232, 255, 0.21)")
        outer_halo.addColorStop(0.55, "rgba(140, 185, 255, 0.07)")
        outer_halo.addColorStop(1.0, "rgba(140, 185, 255, 0.0)")
        bg_ctx.fillStyle = outer_halo
        bg_ctx.beginPath()
        bg_ctx.arc(mx, my, mr * 5.4, 0.0, TWO_PI)
        bg_ctx.fill()

        # Soft diagonal moonlight beam washing toward the snowy clearing
        bg_ctx.save()
        beam = bg_ctx.createLinearGradient(mx, my, W * 0.48, H * 0.78)
        beam.addColorStop(0.0, "rgba(225, 240, 255, 0.09)")
        beam.addColorStop(1.0, "rgba(225, 240, 255, 0.0)")
        bg_ctx.fillStyle = beam
        bg_ctx.beginPath()
        bg_ctx.moveTo(mx - mr * 0.7, my)
        bg_ctx.lineTo(mx + mr * 0.7, my)
        bg_ctx.lineTo(W * 0.70, H * 0.84)
        bg_ctx.lineTo(W * 0.26, H * 0.84)
        bg_ctx.closePath()
        bg_ctx.fill()
        bg_ctx.restore()

        # Faint frosty 22-degree winter moon halo ring
        bg_ctx.strokeStyle = "rgba(205, 232, 255, 0.09)"
        bg_ctx.lineWidth = 2.0
        bg_ctx.beginPath()
        bg_ctx.arc(mx, my, mr * 2.45, 0.0, TWO_PI)
        bg_ctx.stroke()

        moon_g = bg_ctx.createRadialGradient(mx - mr * 0.28, my - mr * 0.28, mr * 0.1, mx, my, mr)
        moon_g.addColorStop(0.0, "#fffdf2")
        moon_g.addColorStop(0.75, "#f4eed5")
        moon_g.addColorStop(1.0, "#c8d6ea")
        bg_ctx.fillStyle = moon_g
        bg_ctx.beginPath()
        bg_ctx.arc(mx, my, mr, 0.0, TWO_PI)
        bg_ctx.fill()

        bg_ctx.fillStyle = "rgba(155, 168, 192, 0.18)"
        for cx_o, cy_o, cr in ((-0.26, -0.14, 0.22), (0.28, 0.18, 0.17), (-0.08, 0.34, 0.12)):
            bg_ctx.beginPath()
            bg_ctx.arc(mx + cx_o * mr, my + cy_o * mr, cr * mr, 0.0, TWO_PI)
            bg_ctx.fill()

        # 4. Distant snow-capped mountain ranges
        def draw_mountain_layer(base_frac, amp, f1, f2, phase, top_col, bot_col, snow_alpha):
            base_y = H * base_frac
            pts = []
            step = max(14.0, W / 84.0)
            x = 0.0
            while x <= W + step:
                r1 = abs(math.sin(x * f1 + phase))
                r2 = math.sin(x * f2 + phase * 1.9) * 0.32
                r3 = math.cos(x * f2 * 2.3 - phase) * 0.12
                y = base_y - (1.0 - r1) * amp + r2 * amp * 0.65 + r3 * amp * 0.5
                pts.append((x, y))
                x += step

            mg = bg_ctx.createLinearGradient(0.0, base_y - amp, 0.0, H)
            mg.addColorStop(0.0, top_col)
            mg.addColorStop(1.0, bot_col)
            bg_ctx.fillStyle = mg
            bg_ctx.beginPath()
            bg_ctx.moveTo(0.0, H)
            for px_m, py_m in pts:
                bg_ctx.lineTo(px_m, py_m)
            bg_ctx.lineTo(W, H)
            bg_ctx.closePath()
            bg_ctx.fill()

            bg_ctx.strokeStyle = f"rgba(205, 228, 255, {snow_alpha:.2f})"
            bg_ctx.lineWidth = 1.4
            bg_ctx.beginPath()
            for idx_m, (px_m, py_m) in enumerate(pts):
                if idx_m == 0:
                    bg_ctx.moveTo(px_m, py_m)
                else:
                    bg_ctx.lineTo(px_m, py_m)
            bg_ctx.stroke()

        draw_mountain_layer(0.75, H * 0.17, 0.0033, 0.0085, 0.7, "#162d50", "#08142b", 0.22)
        draw_mountain_layer(0.80, H * 0.11, 0.0046, 0.0110, 2.3, "#0d203c", "#050d1e", 0.16)

        # 5. Valley mist glow hovering above the distant pine line
        mist = bg_ctx.createLinearGradient(0.0, H * 0.65, 0.0, H * 0.88)
        mist.addColorStop(0.0, "rgba(155, 205, 255, 0.0)")
        mist.addColorStop(0.55, "rgba(135, 192, 245, 0.11)")
        mist.addColorStop(1.0, "rgba(10, 24, 48, 0.0)")
        bg_ctx.fillStyle = mist
        bg_ctx.fillRect(0.0, H * 0.65, W, H * 0.23)

        # 6. Pine-tree ridge silhouettes framing the winter clearing
        bg_ctx.fillStyle = "#040d1d"
        rng_tree = random.Random(20261225)
        tx_p = -10.0
        while tx_p < W + 20.0:
            edge_dist = abs((tx_p / W) - 0.5) * 2.0
            th = rng_tree.uniform(22.0, 48.0) * (0.72 + 0.58 * edge_dist) * clamp(H / 720.0, 0.65, 1.2)
            tw = th * rng_tree.uniform(0.36, 0.48)
            ground_y = H * 0.835 + math.sin(tx_p * 0.0065) * H * 0.018
            bg_ctx.beginPath()
            bg_ctx.moveTo(tx_p, ground_y - th)
            bg_ctx.lineTo(tx_p + tw, ground_y + 10.0)
            bg_ctx.lineTo(tx_p - tw, ground_y + 10.0)
            bg_ctx.closePath()
            bg_ctx.fill()
            tx_p += rng_tree.uniform(11.0, 26.0)

        # Soft snow bank horizon beneath the pine silhouettes
        fg = bg_ctx.createLinearGradient(0.0, H * 0.81, 0.0, H)
        fg.addColorStop(0.0, "#122a4a")
        fg.addColorStop(0.32, "#0a1a33")
        fg.addColorStop(1.0, "#030916")
        bg_ctx.fillStyle = fg
        bg_ctx.beginPath()
        bg_ctx.moveTo(0.0, H)
        for px_h in range(0, int(W) + 20, 20):
            yh = H * 0.83 + math.sin(px_h * 0.005) * H * 0.015 + math.cos(px_h * 0.011) * H * 0.008
            bg_ctx.lineTo(float(px_h), yh)
        bg_ctx.lineTo(W, H)
        bg_ctx.closePath()
        bg_ctx.fill()

        # Subtle vignette framing the entire winter stage
        vig = bg_ctx.createRadialGradient(
            W * 0.5, H * 0.52, min(W, H) * 0.30, W * 0.5, H * 0.5, max(W, H) * 0.78
        )
        vig.addColorStop(0.0, "rgba(0,0,0,0.0)")
        vig.addColorStop(1.0, "rgba(1,3,10,0.52)")
        bg_ctx.fillStyle = vig
        bg_ctx.fillRect(0.0, 0.0, W, H)

    def resize(_evt=None):
        dpr = clamp(float(window.devicePixelRatio or 1.0), 1.0, 1.5)
        view["dpr"] = dpr
        view["W"] = float(window.innerWidth or 800.0)
        view["H"] = float(window.innerHeight or 600.0)
        canvas.width = int(view["W"] * dpr)
        canvas.height = int(view["H"] * dpr)
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
        build_background()

    # --- Pre-rendered glow sprites + crisp 4-point diamond flare ---
    def make_glow_sprite(r, g, b, size=28):
        c = document.createElement("canvas")
        c.width = size
        c.height = size
        sctx = c.getContext("2d")
        half = size * 0.5
        grad = sctx.createRadialGradient(half, half, 0.0, half, half, half)
        grad.addColorStop(0.0, "rgba(255,255,255,1.0)")
        grad.addColorStop(0.20, f"rgba({r},{g},{b},0.96)")
        grad.addColorStop(0.50, f"rgba({r},{g},{b},0.34)")
        grad.addColorStop(1.0, f"rgba({r},{g},{b},0.0)")
        sctx.fillStyle = grad
        sctx.fillRect(0, 0, size, size)
        return c

    def make_flare_sprite(size=48):
        c = document.createElement("canvas")
        c.width = size
        c.height = size
        sctx = c.getContext("2d")
        half = size * 0.5
        grad = sctx.createRadialGradient(half, half, 0.0, half, half, half * 0.55)
        grad.addColorStop(0.0, "rgba(255,255,255,1.0)")
        grad.addColorStop(0.28, "rgba(255,234,158,0.85)")
        grad.addColorStop(1.0, "rgba(255,214,92,0.0)")
        sctx.fillStyle = grad
        sctx.fillRect(0, 0, size, size)
        sctx.fillStyle = "rgba(255,252,232,0.95)"
        for vertical in (False, True):
            sctx.beginPath()
            if not vertical:
                sctx.moveTo(0.0, half)
                sctx.quadraticCurveTo(half, half * 0.88, size, half)
                sctx.quadraticCurveTo(half, half * 1.12, 0.0, half)
            else:
                sctx.moveTo(half, 0.0)
                sctx.quadraticCurveTo(half * 0.88, half, half, size)
                sctx.quadraticCurveTo(half * 1.12, half, half, 0.0)
            sctx.closePath()
            sctx.fill()
        return c

    sprites = [
        make_glow_sprite(255, 255, 255),  # 0: frost white
        make_glow_sprite(38, 226, 134),   # 1: pine emerald
        make_glow_sprite(255, 214, 88),   # 2: luminous gold
        make_glow_sprite(255, 72, 108),   # 3: velvet ruby
        make_glow_sprite(108, 214, 255),  # 4: glacial cyan
        make_glow_sprite(255, 160, 62),   # 5: warm champagne amber
        make_glow_sprite(148, 102, 62),   # 6: cedar wood
        make_glow_sprite(184, 134, 255),  # 7: aurora violet
        make_glow_sprite(255, 152, 206),  # 8: fairy rose pink
        make_flare_sprite(48),            # 9: 4-point diamond flare
    ]

    # --- Deep background twinkling starfield + shooting stars ---
    bg_stars = [
        (
            random.random(),
            rand(0.02, 0.66),
            rand(0.55, 1.85),
            rand(0.8, 3.2),
            rand(0.0, TWO_PI),
            ("#ffffff", "#cde6ff", "#ffecc4", "#e3d6ff")[random.randrange(4)],
            random.random() < 0.09,
        )
        for _ in range(190)
    ]
    shooting_stars = []

    # --- Main 3D Particle Arrays ---
    px, py, pz = [], [], []
    vx, vy, vz = [], [], []
    tx, ty, tz = [], [], []
    gx, gy, gz = [], [], []
    sp, sz, ph = [], [], []
    role = []  # 0=static, 1=scarf_tail, 2=magic_ring, 3=wish_firefly, 4=twinkle_ornament

    def add_particle(wx, wy, wz, sprite_idx, size, p_role=0):
        arm = random.randrange(3)
        u_r = random.random() ** 0.7
        rad = 0.7 + u_r * 5.2
        theta = arm * (TWO_PI / 3.0) + rad * 0.95 + rand(-0.42, 0.42)
        gx.append(math.cos(theta) * rad)
        gy.append(rand(-1.1, 1.1) * (1.0 - 0.55 * u_r) + math.sin(rad * 1.4) * 0.35)
        gz.append(math.sin(theta) * rad)

        px.append(gx[-1])
        py.append(gy[-1])
        pz.append(gz[-1])
        vx.append(0.0)
        vy.append(0.0)
        vz.append(0.0)
        tx.append(wx)
        ty.append(wy)
        tz.append(wz)
        sp.append(sprite_idx)
        sz.append(size)
        ph.append(rand(0.0, TWO_PI))
        role.append(p_role)

    # --- Build Upgraded 3D Christmas World (3,002 particles) ---
    tree_x, tree_base, tree_h = -0.10, -1.28, 3.12

    # 1. Tree trunk (65)
    for _ in range(65):
        a = rand(0.0, TWO_PI)
        r = 0.16 * math.sqrt(rand(0.45, 1.0))
        add_particle(
            tree_x + math.cos(a) * r,
            tree_base - 0.18 + rand(0.0, 0.44),
            math.sin(a) * r,
            6,
            rand(0.045, 0.068),
        )

    # Sculpted evergreen boughs with frosted snow rims (1,080)
    for i in range(1080):
        u = i / 1080.0
        ang = i * GOLDEN_ANGLE * 5.0
        tier_wave = 1.0 + 0.18 * math.sin(u * math.pi * 13.0)
        outer = 0.78 + 0.22 * (random.random() ** 0.65)
        r = (0.04 + (u ** 0.90) * 1.24) * tier_wave * outer
        y = tree_base + tree_h * (1.0 - u) + 0.12
        wx = tree_x + math.cos(ang) * r
        wz = math.sin(ang) * r
        if math.sin(u * math.pi * 13.0) > 0.78 and outer > 0.93:
            add_particle(wx, y, wz, 0, rand(0.044, 0.068))
        elif i % 10 == 0:
            add_particle(wx, y, wz, (2, 3, 4, 8, 5)[(i // 10) % 5], rand(0.080, 0.120), 4)
        else:
            add_particle(wx, y, wz, 1, rand(0.046, 0.080))

    # Double counter-rotating garlands: gold & champagne rose (220)
    for strand in range(2):
        s_col = 2 if strand == 0 else 8
        for i in range(110):
            u = i / 110.0
            ang = (u * TWO_PI * 5.5) * (1.0 if strand == 0 else -1.0) + strand * math.pi
            r = (0.08 + u * 1.24) * (1.0 + 0.07 * math.sin(u * math.pi * 13.0))
            y = tree_base + tree_h * (1.0 - u) + 0.12
            add_particle(tree_x + math.cos(ang) * r, y, math.sin(ang) * r, s_col, rand(0.052, 0.082))

    # Radiant 5-point Star of Bethlehem topper + diamond core (96)
    star_y = tree_base + tree_h + 0.28
    for i in range(86):
        edge = i % 10
        frac = random.random()
        a0 = math.pi * 0.5 + edge * (math.pi / 5.0)
        a1 = math.pi * 0.5 + (edge + 1) * (math.pi / 5.0)
        r0 = 0.37 if edge % 2 == 0 else 0.15
        r1 = 0.15 if edge % 2 == 0 else 0.37
        sx = tree_x + (math.cos(a0) * r0) * (1.0 - frac) + (math.cos(a1) * r1) * frac
        sy = star_y + (math.sin(a0) * r0) * (1.0 - frac) + (math.sin(a1) * r1) * frac
        add_particle(sx, sy, rand(-0.04, 0.04), 2, rand(0.068, 0.11))
    for _ in range(10):
        add_particle(tree_x + rand(-0.04, 0.04), star_y + rand(-0.04, 0.04), 0.0, 9, 0.14, 4)

    # Wrapped glowing gift boxes nestled beneath the tree (186)
    gifts = [
        (tree_x - 0.62, tree_base + 0.14, -0.58, 0.24, 3, 2),
        (tree_x + 0.56, tree_base + 0.12, -0.52, 0.20, 4, 0),
        (tree_x - 0.14, tree_base + 0.10, -0.78, 0.18, 8, 2),
    ]
    for gcx, gcy, gcz, gs, box_col, rib_col in gifts:
        for _ in range(28):
            face = random.randrange(6)
            u_a, u_b = rand(-gs, gs), rand(-gs, gs)
            if face == 0:
                gx_p, gy_p, gz_p = u_a, u_b, -gs
            elif face == 1:
                gx_p, gy_p, gz_p = u_a, u_b, gs
            elif face == 2:
                gx_p, gy_p, gz_p = -gs, u_a, u_b
            elif face == 3:
                gx_p, gy_p, gz_p = gs, u_a, u_b
            elif face == 4:
                gx_p, gy_p, gz_p = u_a, gs, u_b
            else:
                gx_p, gy_p, gz_p = u_a, -gs, u_b
            add_particle(gcx + gx_p, gcy + gy_p, gcz + gz_p, box_col, 0.056)
        for k in range(17):
            u = (k / 16.0) * 2.0 - 1.0
            add_particle(gcx + u * gs, gcy + gs + 0.02, gcz, rib_col, 0.055)
            add_particle(gcx, gcy + gs + 0.02, gcz + u * gs, rib_col, 0.055)

    # Swirling magic stardust ring orbiting the tree base (95)
    for i in range(95):
        ang = (i / 95.0) * TWO_PI
        rad = 1.48 + 0.16 * math.sin(ang * 3.0)
        ry = tree_base + 0.02 + math.sin(ang * 2.0) * 0.10
        add_particle(
            tree_x + math.cos(ang) * rad,
            ry,
            math.sin(ang) * rad,
            2 if i % 2 == 0 else 4,
            rand(0.048, 0.082),
            2,
        )

    # 2. Enchanted Snowman via 3D Fibonacci spheres
    sm_x, sm_z = 1.62, 0.25
    for cy, sr, cnt in (
        (tree_base + 0.44, 0.52, 175),
        (tree_base + 1.12, 0.37, 138),
        (tree_base + 1.64, 0.26, 107),
    ):
        for i in range(cnt):
            yy = 1.0 - (2.0 * (i + 0.5)) / float(cnt)
            rr = math.sqrt(max(0.0, 1.0 - yy * yy))
            theta = i * GOLDEN_ANGLE
            add_particle(
                sm_x + math.cos(theta) * rr * sr,
                cy + yy * sr,
                sm_z + math.sin(theta) * rr * sr,
                4 if yy < -0.45 else 0,
                rand(0.048, 0.072),
            )

    head_y, torso_y = tree_base + 1.64, tree_base + 1.12
    for by in (torso_y + 0.13, torso_y, torso_y - 0.13):
        add_particle(sm_x, by, sm_z - 0.39, 3, 0.075)
    add_particle(sm_x - 0.09, head_y + 0.06, sm_z - 0.26, 4, 0.062)
    add_particle(sm_x + 0.09, head_y + 0.06, sm_z - 0.26, 4, 0.062)
    for k in range(5):
        a = math.pi * (0.24 + k * 0.13)
        add_particle(
            sm_x + math.cos(a) * 0.11,
            head_y - 0.03 - math.sin(a) * 0.07,
            sm_z - 0.26,
            4,
            0.036,
        )
    for k in range(18):
        u = k / 18.0
        nr = (1.0 - u) * 0.055
        na = k * GOLDEN_ANGLE
        add_particle(sm_x + math.cos(na) * nr, head_y + math.sin(na) * nr, sm_z - 0.24 - u * 0.29, 5, 0.056)
    for side in (-1.0, 1.0):
        ang = 0.42 if side > 0 else math.pi - 0.42
        for k in range(12):
            u = k / 11.0
            add_particle(
                sm_x + side * 0.33 + math.cos(ang) * u * 0.46,
                torso_y + 0.08 + math.sin(ang) * u * 0.42,
                sm_z,
                6,
                0.044,
            )
    neck_y = tree_base + 1.40
    for i in range(44):
        a = (i / 44.0) * TWO_PI
        add_particle(sm_x + math.cos(a) * 0.29, neck_y, sm_z + math.sin(a) * 0.29, 3, 0.065)
    for i in range(22):
        u = i / 22.0
        add_particle(sm_x + 0.24 + u * 0.38, neck_y - u * 0.22, sm_z - 0.13, 3, 0.064, 1)
    hat_y = head_y + 0.22
    for i in range(36):
        a = (i / 36.0) * TWO_PI
        add_particle(sm_x + math.cos(a) * 0.31, hat_y, sm_z + math.sin(a) * 0.31, 4, 0.052)
    for i in range(26):
        a = (i / 26.0) * TWO_PI
        add_particle(sm_x + math.cos(a) * 0.20, hat_y + 0.05, sm_z + math.sin(a) * 0.20, 2, 0.055)
    for i in range(42):
        a = (i / 42.0) * TWO_PI * 2.0
        add_particle(sm_x + math.cos(a) * 0.19, hat_y + 0.08 + (i / 42.0) * 0.35, sm_z + math.sin(a) * 0.19, 4, 0.048)

    # 3. Ornate Magical Wishing Board portal (x=-1.92)
    wb_x, wb_y, wb_z = -1.92, tree_base + 0.98, 0.16
    wb_w, wb_h = 0.64, 0.52
    for i in range(132):
        per = (i / 132.0) * 4.0
        if per < 1.0:
            fx, fy = -wb_w + per * (2.0 * wb_w), -wb_h
        elif per < 2.0:
            fx, fy = wb_w, -wb_h + (per - 1.0) * (2.0 * wb_h)
        elif per < 3.0:
            u_arc = per - 2.0
            fx, fy = wb_w - u_arc * (2.0 * wb_w), wb_h + math.sin(u_arc * math.pi) * 0.26
        else:
            fx, fy = -wb_w, wb_h - (per - 3.0) * (2.0 * wb_h)
        add_particle(wb_x + fx, wb_y + fy, wb_z, 2, rand(0.058, 0.095))
    for sx_off in (-0.18, 0.18):
        for i in range(14):
            fy = tree_base + (i / 14.0) * (wb_y - wb_h - tree_base)
            add_particle(wb_x + sx_off, fy, wb_z, 6, 0.050)
    for i in range(28):
        a = (i / 28.0) * TWO_PI
        add_particle(
            wb_x + math.cos(a) * 0.86,
            wb_y + math.sin(a) * 0.72,
            wb_z + rand(-0.2, 0.2),
            2 if i % 2 == 0 else 8,
            rand(0.048, 0.075),
            3,
        )

    # 4. Shimmering Moonlit Snow Clearing (430)
    for _ in range(430):
        gx_w = rand(-3.7, 3.7)
        gz_w = rand(-2.5, 2.7)
        gy_w = tree_base - 0.12 + 0.17 * math.sin(gx_w * 0.88) + 0.11 * math.cos(gz_w * 1.1)
        col = 4 if random.random() < 0.34 else (2 if random.random() < 0.08 else 0)
        add_particle(gx_w, gy_w, gz_w, col, rand(0.036, 0.068))

    num_p = len(px)

    # --- Falling Snow & 6-Fold Hexagonal Crystal Snowflakes ---
    snow_x = [random.random() for _ in range(135)]
    snow_y = [random.random() for _ in range(135)]
    snow_z = [rand(0.32, 1.0) for _ in range(135)]
    snow_ph = [rand(0.0, TWO_PI) for _ in range(135)]
    snow_ang = [rand(0.0, TWO_PI) for _ in range(135)]
    snow_spin = [rand(-0.85, 0.85) for _ in range(135)]
    snow_crystal = [random.random() < 0.34 for _ in range(135)]

    fireflies = [
        {
            "x": random.random(),
            "y": rand(0.30, 0.96),
            "spd": rand(0.012, 0.032),
            "ph": rand(0.0, TWO_PI),
            "r": rand(4.0, 9.0),
            "sp": 2 if i % 3 != 0 else 8,
        }
        for i in range(28)
    ]

    # --- Two-Stage Critically Damped Spring Camera State ---
    st = {
        "mode": "vortex",
        "elapsed": 0.0,
        "last_ts": 0.0,
        "raw_mx": 0.0,
        "raw_my": 0.0,
        "smooth_mx": 0.0,
        "smooth_my": 0.0,
        "cam_yaw": 0.0,
        "cam_pitch": 0.08,
        "yaw_vel": 0.0,
        "pitch_vel": 0.0,
        "idle_time": 3.0,
        "drift_phase": 0.0,
        "hover_btn": False,
        "shock_r": 0.0,
        "shock_alpha": 0.0,
        "shock_x": 0.0,
        "shock_y": 0.0,
        "last_trail_t": 0.0,
        "hint_timer": 10.0,
    }

    wish_meteors = []
    wish_stars = []
    sparks = []
    cursor_trail = []
    toast = {"text": "", "timer": 0.0}
    board_rect = {"x0": 0.0, "y0": 0.0, "x1": 0.0, "y1": 0.0}
    btn_rect = {"x0": 0.0, "y0": 0.0, "x1": 0.0, "y1": 0.0}

    def load_wishes():
        try:
            raw = window.localStorage.getItem(STORAGE_KEY)
            if not is_none(raw) and raw:
                return json.loads(str(raw))
        except Exception:
            pass
        return []

    def save_wishes(items):
        try:
            window.localStorage.setItem(STORAGE_KEY, json.dumps(items))
        except Exception:
            pass

    wishes = load_wishes()
    for idx, text in enumerate(wishes):
        fx = 0.16 + ((idx * 0.6180339887) % 0.68)
        fy = 0.13 + (((idx * 0.3819660113) + 0.05) % 0.22)
        wish_stars.append({"fx": fx, "fy": fy, "text": text, "ph": idx * 1.3})

    def explode_particles(strength=5.8):
        for i in range(num_p):
            a = rand(0.0, TWO_PI)
            b = rand(-1.0, 1.0)
            r = math.sqrt(max(0.0, 1.0 - b * b))
            spd = strength * rand(0.32, 1.12)
            vx[i] += math.cos(a) * r * spd
            vy[i] += b * spd
            vz[i] += math.sin(a) * r * spd

    def burst_at(mx, my, count=42, primary_sp=2):
        for k in range(count):
            ang = rand(0.0, TWO_PI)
            spd = rand(40.0, 225.0)
            s_idx = 9 if k % 7 == 0 else (primary_sp if random.random() < 0.65 else 0)
            sparks.append({
                "x": mx,
                "y": my,
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd - 22.0,
                "life": 1.0,
                "decay": rand(0.75, 1.55),
                "r": rand(8.0, 16.0) if s_idx == 9 else rand(5.0, 13.0),
                "sp": s_idx,
            })

    def prompt_wish():
        recent = "\n".join("✦ " + w for w in wishes[-4:]) if wishes else "(no wishes yet)"
        try:
            ans = window.prompt(
                f"Magical Wishing Board ({len(wishes)} wishes)\n{recent}\n\nWrite a new Christmas wish:"
            )
        except Exception:
            ans = None
        if is_none(ans) or ans is None:
            return
        text = str(ans).strip()
        if not text:
            return
        text = text[:100]
        wishes.append(text)
        save_wishes(wishes)
        W, H = view["W"], view["H"]
        p0x = (board_rect["x0"] + board_rect["x1"]) * 0.5
        p0y = (board_rect["y0"] + board_rect["y1"]) * 0.5
        if p0x <= 0.0:
            p0x, p0y = W * 0.25, H * 0.58
        p2x, p2y = rand(W * 0.14, W * 0.86), rand(H * 0.14, H * 0.34)
        p1x = (p0x + p2x) * 0.5 + rand(-W * 0.14, W * 0.14)
        p1y = min(p0y, p2y) - H * 0.18
        wish_meteors.append({
            "t": 0.0,
            "p0": (p0x, p0y),
            "p1": (p1x, p1y),
            "p2": (p2x, p2y),
            "text": text,
        })
        toast["text"] = "Wish released to the stars!"
        toast["timer"] = 2.6

    def ease_deadzone(x, dz=0.045):
        ax = abs(x)
        if ax <= dz:
            return 0.0
        n = (ax - dz) / (0.5 - dz)
        curved = n ** 1.28
        return (curved * 0.5) if x > 0.0 else (-curved * 0.5)

    def on_pointer_move(evt):
        W, H = view["W"], view["H"]
        mx, my = float(evt.clientX), float(evt.clientY)
        over_btn = (
            st["mode"] == "world"
            and btn_rect["x0"] <= mx <= btn_rect["x1"]
            and btn_rect["y0"] <= my <= btn_rect["y1"]
        )
        over_board = (
            st["mode"] == "world"
            and board_rect["x0"] <= mx <= board_rect["x1"]
            and board_rect["y0"] <= my <= board_rect["y1"]
        )
        st["hover_btn"] = over_btn
        canvas.style.cursor = "pointer" if (st["mode"] == "vortex" or over_btn or over_board) else "default"

        if st["elapsed"] - st["last_trail_t"] > 0.028 and len(cursor_trail) < 42:
            st["last_trail_t"] = st["elapsed"]
            cursor_trail.append({
                "x": mx + rand(-3.0, 3.0),
                "y": my + rand(-3.0, 3.0),
                "vx": rand(-12.0, 12.0),
                "vy": rand(-24.0, -4.0),
                "life": 1.0,
                "r": rand(5.5, 11.5),
                "sp": 9 if random.random() < 0.22 else (2 if random.random() < 0.6 else 4),
            })

        if str(evt.pointerType) == "touch":
            return
        st["raw_mx"] = clamp((mx / W) - 0.5, -0.5, 0.5)
        st["raw_my"] = clamp((my / H) - 0.5, -0.5, 0.5)
        st["idle_time"] = 0.0

    def on_pointer_leave(_evt=None):
        st["raw_mx"] = 0.0
        st["raw_my"] = 0.0
        st["hover_btn"] = False

    def on_click(evt):
        mx = float(evt.clientX)
        my = float(evt.clientY)
        W, H = view["W"], view["H"]

        if st["mode"] == "vortex":
            st["mode"] = "world"
            st["shock_x"], st["shock_y"] = mx, my
            st["shock_r"], st["shock_alpha"] = 12.0, 0.95
            explode_particles(5.8)
            burst_at(mx, my, 58, 2)
            return

        if (btn_rect["x0"] <= mx <= btn_rect["x1"] and btn_rect["y0"] <= my <= btn_rect["y1"]) or (
            board_rect["x0"] <= mx <= board_rect["x1"] and board_rect["y0"] <= my <= board_rect["y1"]
        ):
            prompt_wish()
            return

        for ws in wish_stars:
            dx = mx - ws["fx"] * W
            dy = my - ws["fy"] * H
            if dx * dx + dy * dy < 576.0:
                toast["text"] = ws["text"]
                toast["timer"] = 4.0
                burst_at(ws["fx"] * W, ws["fy"] * H, 26, 2)
                return

        st["shock_x"], st["shock_y"] = mx, my
        st["shock_r"], st["shock_alpha"] = 8.0, 0.65
        burst_at(mx, my, 36, 2)
        explode_particles(1.5)

    def on_keydown(evt):
        k = str(evt.key).lower()
        if k == "w" and st["mode"] == "world":
            prompt_wish()
        elif k == " " and st["mode"] == "world":
            explode_particles(4.8)

    def draw_aurora(elapsed, W, H):
        """Fluid Northern Lights curtain ribbons sweeping behind the 3D world."""
        ctx.save()
        ctx.globalCompositeOperation = "lighter"
        bands = (
            (H * 0.16, 70.0, "rgba(46, 232, 178, 0.14)", "rgba(82, 224, 240, 0.0)", 0.34, 0.0),
            (H * 0.22, 82.0, "rgba(150, 110, 255, 0.12)", "rgba(255, 130, 200, 0.0)", 0.26, 2.1),
            (H * 0.13, 56.0, "rgba(92, 236, 212, 0.10)", "rgba(110, 210, 255, 0.0)", 0.42, 4.3),
        )
        step = max(24.0, W / 34.0)
        for base_y, ribbon_h, col_mid, col_edge, spd, phase in bands:
            grad = ctx.createLinearGradient(0.0, base_y - ribbon_h - 48.0, 0.0, base_y + 48.0)
            grad.addColorStop(0.0, col_edge)
            grad.addColorStop(0.45, col_mid)
            grad.addColorStop(0.85, "rgba(46, 220, 190, 0.04)")
            grad.addColorStop(1.0, col_edge)
            ctx.fillStyle = grad
            ctx.beginPath()
            x = 0.0
            pts_top = []
            while x <= W + step:
                wave = (
                    math.sin(x * 0.0042 + elapsed * spd + phase) * 28.0
                    + math.cos(x * 0.0095 - elapsed * (spd * 0.7) + phase) * 14.0
                )
                y_bot = base_y + wave
                if x == 0.0:
                    ctx.moveTo(x, y_bot)
                else:
                    ctx.lineTo(x, y_bot)
                pts_top.append((x, y_bot - ribbon_h - math.sin(x * 0.007 + elapsed * 0.5 + phase) * 18.0))
                x += step
            for px_a, py_a in pts_top[::-1]:
                ctx.lineTo(px_a, py_a)
            ctx.closePath()
            ctx.fill()
        ctx.restore()

    def draw_crystal_flake(x, y, radius, angle, alpha):
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(angle)
        ctx.strokeStyle = f"rgba(232, 246, 255, {alpha:.2f})"
        ctx.lineWidth = max(0.85, radius * 0.115)
        ctx.lineCap = "round"
        ctx.beginPath()
        for arm in range(6):
            ang = arm * (TWO_PI / 6.0)
            ca, sa = math.cos(ang), math.sin(ang)
            ctx.moveTo(0.0, 0.0)
            ctx.lineTo(ca * radius, sa * radius)
            bx, by = ca * radius * 0.60, sa * radius * 0.60
            bl = radius * 0.34
            for off in (-0.85, 0.85):
                ctx.moveTo(bx, by)
                ctx.lineTo(bx + math.cos(ang + off) * bl, by + math.sin(ang + off) * bl)
        ctx.stroke()
        ctx.restore()

    def draw_festive_title(text, cx, cy, font_px, elapsed, alpha=1.0):
        """Render gold-gradient calligraphic title with subtle twinkling diamond flourishes."""
        ctx.save()
        ctx.globalAlpha = alpha
        ctx.textAlign = "center"
        ctx.textBaseline = "middle"
        ctx.font = f"{font_px}px {TITLE_FONT}"
        tw = ctx.measureText(text).width
        grad = ctx.createLinearGradient(cx, cy - font_px * 0.55, cx, cy + font_px * 0.55)
        grad.addColorStop(0.0, "#fffdf2")
        grad.addColorStop(0.50, "#ffe08a")
        grad.addColorStop(1.0, "#e5a63e")
        ctx.shadowColor = "rgba(255, 198, 86, 0.72)"
        ctx.shadowBlur = 18.0
        ctx.fillStyle = grad
        ctx.fillText(text, cx, cy)
        ctx.shadowBlur = 0.0

        ctx.globalCompositeOperation = "lighter"
        fl_r = font_px * (0.28 + 0.08 * math.sin(elapsed * 2.8))
        for side in (-1.0, 1.0):
            fx_d = cx + side * (tw * 0.5 + font_px * 0.55)
            ctx.drawImage(sprites[9], fx_d - fl_r, cy - fl_r, fl_r * 2.0, fl_r * 2.0)
        ctx.restore()

    def frame(ts=0.0):
        try:
            W, H = view["W"], view["H"]
            t = float(ts) * 0.001
            dt = (t - st["last_ts"]) if st["last_ts"] > 0.0 else 0.016
            if dt > 0.05:
                dt = 0.05
            st["last_ts"] = t
            st["elapsed"] += dt
            elapsed = st["elapsed"]
            is_vortex = st["mode"] == "vortex"

            # 1. Pre-rendered moonlit sky, mountains & pine ridge
            ctx.globalCompositeOperation = "source-over"
            ctx.drawImage(bg_canvas, 0.0, 0.0, W, H)

            # 2. Deep-field twinkling starfield
            for bx, by, br, bspd, bph, bcol, has_flare in bg_stars:
                tw = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(elapsed * bspd + bph))
                ctx.globalAlpha = tw
                ctx.fillStyle = bcol
                ctx.beginPath()
                ctx.arc(bx * W, by * H, br, 0.0, TWO_PI)
                ctx.fill()
                if has_flare and tw > 0.72:
                    fr = br * 5.2 * tw
                    ctx.globalCompositeOperation = "lighter"
                    ctx.drawImage(sprites[9], bx * W - fr, by * H - fr, fr * 2.0, fr * 2.0)
                    ctx.globalCompositeOperation = "source-over"
            ctx.globalAlpha = 1.0

            # 3. Occasional shooting stars crossing the winter sky
            if random.random() < 0.0045 and len(shooting_stars) < 2:
                shooting_stars.append({
                    "x": rand(W * 0.10, W * 0.75),
                    "y": rand(H * 0.05, H * 0.24),
                    "vx": rand(240.0, 380.0),
                    "vy": rand(80.0, 145.0),
                    "life": 1.0,
                })
            for ss in shooting_stars[:]:
                ss["life"] -= dt * 0.85
                ss["x"] += ss["vx"] * dt
                ss["y"] += ss["vy"] * dt
                if ss["life"] <= 0.0:
                    shooting_stars.remove(ss)
                    continue
                tail = 68.0 * ss["life"]
                sg = ctx.createLinearGradient(
                    ss["x"], ss["y"], ss["x"] - tail * 0.94, ss["y"] - tail * 0.34
                )
                sg.addColorStop(0.0, f"rgba(255, 250, 224, {ss['life']:.2f})")
                sg.addColorStop(1.0, "rgba(255, 250, 224, 0.0)")
                ctx.strokeStyle = sg
                ctx.lineWidth = 2.0
                ctx.beginPath()
                ctx.moveTo(ss["x"], ss["y"])
                ctx.lineTo(ss["x"] - tail * 0.94, ss["y"] - tail * 0.34)
                ctx.stroke()

            # 4. Animated Northern Lights aurora curtains
            draw_aurora(elapsed, W, H)

            # 5. Ultra-stable two-stage camera smoothing (low-pass + critically damped spring)
            st["idle_time"] += dt
            if is_vortex:
                st["drift_phase"] += dt * 0.28
                st["cam_yaw"] = st["drift_phase"]
                st["cam_pitch"] = 0.16 * math.sin(elapsed * 0.36)
                st["yaw_vel"] = 0.0
                st["pitch_vel"] = 0.0
            else:
                lp = 1.0 - math.exp(-dt * 4.2)
                st["smooth_mx"] += (st["raw_mx"] - st["smooth_mx"]) * lp
                st["smooth_my"] += (st["raw_my"] - st["smooth_my"]) * lp
                emx = ease_deadzone(st["smooth_mx"], 0.045)
                emy = ease_deadzone(st["smooth_my"], 0.045)

                idle_blend = clamp((st["idle_time"] - 2.0) * 0.45, 0.0, 1.0)
                st["drift_phase"] += dt * 0.22 * idle_blend
                idle_yaw = math.sin(st["drift_phase"]) * 0.095 * idle_blend

                desired_yaw = emx * 0.72 + idle_yaw
                desired_pitch = clamp(0.085 + emy * 0.28, 0.01, 0.24)
                omega = 3.2

                acc_y = omega * omega * (desired_yaw - st["cam_yaw"]) - 2.0 * omega * st["yaw_vel"]
                st["yaw_vel"] += acc_y * dt
                st["cam_yaw"] += st["yaw_vel"] * dt

                acc_p = omega * omega * (desired_pitch - st["cam_pitch"]) - 2.0 * omega * st["pitch_vel"]
                st["pitch_vel"] += acc_p * dt
                st["cam_pitch"] += st["pitch_vel"] * dt

            cy, sy = math.cos(st["cam_yaw"]), math.sin(st["cam_yaw"])
            cp, sp_ang = math.cos(st["cam_pitch"]), math.sin(st["cam_pitch"])
            if W >= H:
                cam_dist = 6.3
                focal = min(W, H) * 0.94
            else:
                cam_dist = 7.6
                focal = W * 1.15
            cx_scr = W * 0.50
            cy_scr = H * 0.56

            def project(wx, wy, wz):
                rx = wx * cy - wz * sy
                rz = wx * sy + wz * cy
                ry = wy * cp - rz * sp_ang
                rz2 = wy * sp_ang + rz * cp + cam_dist
                if rz2 < 0.6:
                    return None
                inv = focal / rz2
                return cx_scr + rx * inv, cy_scr - ry * inv, inv

            # 6. Ground glow pools, Star topper halo & Wishing Board portal parchment
            ctx.globalCompositeOperation = "lighter"
            if not is_vortex:
                for gx_a, gy_a, gz_a, rad_w, col_idx, alph in (
                    (tree_x, tree_base - 0.14, 0.0, 2.2, 2, 0.24),
                    (tree_x, star_y, 0.0, 1.35, 2, 0.30),
                    (sm_x, tree_base - 0.10, sm_z, 1.35, 4, 0.18),
                    (wb_x, wb_y, wb_z, 1.25, 2, 0.24),
                ):
                    pr = project(gx_a, gy_a, gz_a)
                    if pr is not None:
                        sx_a, sy_a, inv_a = pr
                        rr = rad_w * inv_a * 0.55
                        ctx.globalAlpha = alph
                        ctx.drawImage(
                            sprites[col_idx],
                            sx_a - rr,
                            sy_a - rr * (0.65 if gy_a < tree_base else 1.0),
                            rr * 2.0,
                            rr * (1.3 if gy_a < tree_base else 2.0),
                        )
                ctx.globalAlpha = 1.0

            wb_pr = project(wb_x, wb_y, wb_z)
            if wb_pr is not None:
                bsx, bsy, wb_sc = wb_pr
                board_rect["x0"], board_rect["x1"] = bsx - 0.72 * wb_sc, bsx + 0.72 * wb_sc
                board_rect["y0"], board_rect["y1"] = bsy - 0.68 * wb_sc, bsy + 0.68 * wb_sc
                if not is_vortex:
                    bw_p = 0.54 * wb_sc
                    bh_p = 0.44 * wb_sc
                    ctx.globalCompositeOperation = "source-over"
                    draw_round_rect(ctx, bsx - bw_p, bsy - bh_p, bw_p * 2.0, bh_p * 2.0, 12.0)
                    pg = ctx.createRadialGradient(bsx, bsy, 2.0, bsx, bsy, bh_p * 1.35)
                    pg.addColorStop(0.0, "rgba(255, 224, 130, 0.28)")
                    pg.addColorStop(1.0, "rgba(255, 195, 90, 0.04)")
                    ctx.fillStyle = pg
                    ctx.fill()
                    ctx.globalCompositeOperation = "lighter"

            # 7. Simulate & render all 3,002 3D particles with additive bloom
            stiff = 1.6 if is_vortex else 21.0
            damp = 0.90 if is_vortex else 0.85
            damp_step = damp ** (dt * 60.0)
            ring_cos, ring_sin = math.cos(elapsed * 0.55), math.sin(elapsed * 0.55)

            for i in range(num_p):
                if is_vortex:
                    tgt_x = gx[i]
                    tgt_y = gy[i] + math.sin(elapsed * 0.8 + ph[i]) * 0.22
                    tgt_z = gz[i]
                else:
                    r_id = role[i]
                    if r_id == 0 or r_id == 4:
                        tgt_x, tgt_y, tgt_z = tx[i], ty[i], tz[i]
                    elif r_id == 1:
                        u_off = clamp((tx[i] - (sm_x + 0.24)) / 0.38, 0.0, 1.0)
                        tgt_x = tx[i]
                        tgt_y = ty[i] + math.sin(elapsed * 4.4 - u_off * 4.8) * 0.055 * u_off
                        tgt_z = tz[i] + math.cos(elapsed * 3.1 - u_off * 3.0) * 0.04 * u_off
                    elif r_id == 2:
                        dx_t = tx[i] - tree_x
                        dz_t = tz[i]
                        tgt_x = tree_x + dx_t * ring_cos - dz_t * ring_sin
                        tgt_y = ty[i] + math.sin(elapsed * 2.2 + ph[i]) * 0.05
                        tgt_z = dx_t * ring_sin + dz_t * ring_cos
                    else:
                        tgt_x = tx[i] + math.sin(elapsed * 1.4 + ph[i]) * 0.08
                        tgt_y = ty[i] + math.cos(elapsed * 1.8 + ph[i]) * 0.09
                        tgt_z = tz[i] + math.sin(elapsed * 1.1 + ph[i] * 1.5) * 0.08

                vx[i] = (vx[i] + (tgt_x - px[i]) * stiff * dt) * damp_step
                vy[i] = (vy[i] + (tgt_y - py[i]) * stiff * dt) * damp_step
                vz[i] = (vz[i] + (tgt_z - pz[i]) * stiff * dt) * damp_step
                px[i] += vx[i] * dt
                py[i] += vy[i] * dt
                pz[i] += vz[i] * dt

                rx = px[i] * cy - pz[i] * sy
                rz = px[i] * sy + pz[i] * cy
                ry = py[i] * cp - rz * sp_ang
                rz2 = py[i] * sp_ang + rz * cp + cam_dist
                if rz2 < 0.6:
                    continue
                inv = focal / rz2
                sx = cx_scr + rx * inv
                sy_p = cy_scr - ry * inv
                if sx < -42.0 or sx > W + 42.0 or sy_p < -42.0 or sy_p > H + 42.0:
                    continue

                tw = 0.78 + 0.30 * math.sin(elapsed * 3.1 + ph[i])
                r_px = sz[i] * inv * tw
                if r_px < 1.8:
                    r_px = 1.8
                elif r_px > 28.0:
                    r_px = 28.0
                s_id = sp[i]
                ctx.drawImage(sprites[s_id], sx - r_px, sy_p - r_px, r_px * 2.0, r_px * 2.0)

                if role[i] == 4 and tw > 1.03:
                    fl = r_px * 1.85
                    ctx.drawImage(sprites[9], sx - fl, sy_p - fl, fl * 2.0, fl * 2.0)

            # 8. Expanding shockwave ring on click/awakening
            if st["shock_alpha"] > 0.01:
                st["shock_r"] += dt * 520.0
                st["shock_alpha"] *= 0.90 ** (dt * 60.0)
                ctx.strokeStyle = f"rgba(255, 226, 138, {st['shock_alpha']:.2f})"
                ctx.lineWidth = 2.6 * st["shock_alpha"]
                ctx.beginPath()
                ctx.arc(st["shock_x"], st["shock_y"], st["shock_r"], 0.0, TWO_PI)
                ctx.stroke()

            # 9. Permanent golden wish stars in the sky
            for ws in wish_stars:
                wx_s, wy_s = ws["fx"] * W, ws["fy"] * H
                pulse = 14.0 + 5.0 * math.sin(elapsed * 2.5 + ws["ph"])
                ctx.drawImage(sprites[2], wx_s - pulse, wy_s - pulse, pulse * 2.0, pulse * 2.0)
                fl = pulse * 1.15
                ctx.drawImage(sprites[9], wx_s - fl, wy_s - fl, fl * 2.0, fl * 2.0)

            # 10. Quadratic Bezier shooting wish meteors
            for m in wish_meteors[:]:
                m["t"] += dt * 0.64
                u = min(1.0, m["t"])
                inv_u = 1.0 - u
                p0x, p0y = m["p0"]
                p1x, p1y = m["p1"]
                p2x, p2y = m["p2"]
                mx_p = inv_u * inv_u * p0x + 2.0 * inv_u * u * p1x + u * u * p2x
                my_p = inv_u * inv_u * p0y + 2.0 * inv_u * u * p1y + u * u * p2y
                for k in range(1, 9):
                    tu = max(0.0, u - k * 0.024)
                    ti = 1.0 - tu
                    tx_m = ti * ti * p0x + 2.0 * ti * tu * p1x + tu * tu * p2x
                    ty_m = ti * ti * p0y + 2.0 * ti * tu * p1y + tu * tu * p2y
                    rr = 14.0 - k * 1.25
                    ctx.drawImage(sprites[2], tx_m - rr, ty_m - rr, rr * 2.0, rr * 2.0)
                ctx.drawImage(sprites[9], mx_p - 24.0, my_p - 24.0, 48.0, 48.0)
                if m["t"] >= 1.0:
                    burst_at(p2x, p2y, 44, 2)
                    wish_stars.append({"fx": p2x / W, "fy": p2y / H, "text": m["text"], "ph": rand(0.0, TWO_PI)})
                    wish_meteors.remove(m)

            # 11. Floating warm fireflies rising through the clearing
            for ff in fireflies:
                ff["y"] -= ff["spd"] * dt
                if ff["y"] < 0.24:
                    ff["y"] = 0.98
                    ff["x"] = random.random()
                fx_f = (ff["x"] + math.sin(elapsed * 0.9 + ff["ph"]) * 0.025) * W
                fy_f = ff["y"] * H
                fp = ff["r"] * (0.65 + 0.35 * math.sin(elapsed * 2.8 + ff["ph"]))
                ctx.drawImage(sprites[ff["sp"]], fx_f - fp, fy_f - fp, fp * 2.0, fp * 2.0)

            # 12. Cursor stardust trail & click bursts
            for ct in cursor_trail[:]:
                ct["life"] -= dt * 1.45
                if ct["life"] <= 0.0:
                    cursor_trail.remove(ct)
                    continue
                ct["x"] += ct["vx"] * dt
                ct["y"] += ct["vy"] * dt
                rr = ct["r"] * ct["life"]
                ctx.globalAlpha = ct["life"]
                ctx.drawImage(sprites[ct["sp"]], ct["x"] - rr, ct["y"] - rr, rr * 2.0, rr * 2.0)
            ctx.globalAlpha = 1.0

            for s in sparks[:]:
                s["life"] -= s["decay"] * dt
                if s["life"] <= 0.0:
                    sparks.remove(s)
                    continue
                s["vy"] += 155.0 * dt
                s["x"] += s["vx"] * dt
                s["y"] += s["vy"] * dt
                rr = s["r"] * s["life"]
                ctx.drawImage(sprites[s["sp"]], s["x"] - rr, s["y"] - rr, rr * 2.0, rr * 2.0)

            # 13. Parallax Snowfall & Detailed 6-Fold Hexagonal Crystal Snowflakes
            ctx.globalCompositeOperation = "source-over"
            for i in range(len(snow_x)):
                snow_y[i] += (0.042 + 0.078 * snow_z[i]) * dt
                snow_x[i] += (math.sin(elapsed * 0.7 + snow_ph[i]) * 0.015 + 0.006 * snow_z[i]) * dt
                snow_ang[i] += snow_spin[i] * dt
                if snow_y[i] > 1.04:
                    snow_y[i] = -0.04
                    snow_x[i] = random.random()
                if snow_x[i] > 1.04:
                    snow_x[i] = -0.04
                elif snow_x[i] < -0.04:
                    snow_x[i] = 1.04
                fx_p, fy_p = snow_x[i] * W, snow_y[i] * H
                alpha_s = 0.32 + 0.55 * snow_z[i]
                if snow_crystal[i]:
                    draw_crystal_flake(fx_p, fy_p, 4.0 + 4.8 * snow_z[i], snow_ang[i], alpha_s)
                else:
                    ctx.fillStyle = f"rgba(240, 248, 255, {alpha_s:.2f})"
                    ctx.beginPath()
                    ctx.arc(fx_p, fy_p, 1.2 + 2.1 * snow_z[i], 0.0, TWO_PI)
                    ctx.fill()

            # 14. Festive Calligraphic Typography & Glassmorphic Canvas HUD
            if is_vortex:
                title_px = int(clamp(W * 0.068, 34.0, 68.0))
                draw_festive_title(TITLE_TEXT, W * 0.5, H * 0.43, title_px, elapsed)
                pulse_a = 0.68 + 0.32 * math.sin(elapsed * 2.2)
                ctx.textAlign = "center"
                ctx.textBaseline = "middle"
                ctx.font = f'italic 500 {int(clamp(W * 0.021, 14.0, 21.0))}px "Cormorant Garamond", Georgia, serif'
                ctx.fillStyle = f"rgba(218, 236, 255, {pulse_a:.2f})"
                ctx.fillText("✦  Click anywhere to awaken the magic  ✦", W * 0.5, H * 0.525)
            else:
                st["hint_timer"] = max(0.0, st["hint_timer"] - dt)
                title_px = int(clamp(W * 0.046, 28.0, 48.0))
                draw_festive_title(TITLE_TEXT, W * 0.5, 40.0, title_px, elapsed)

                ctx.textAlign = "center"
                ctx.textBaseline = "middle"
                ctx.font = 'italic 500 15px "Cormorant Garamond", Georgia, serif'
                ctx.fillStyle = "rgba(214, 232, 255, 0.80)"
                ctx.fillText(SUBTITLE_TEXT, W * 0.5, 70.0)

                if board_rect["x1"] > board_rect["x0"]:
                    ctx.font = '600 15px "Cormorant Garamond", Georgia, serif'
                    ctx.fillStyle = "#ffe9a6"
                    ctx.shadowColor = "rgba(255, 200, 90, 0.7)"
                    ctx.shadowBlur = 10.0
                    ctx.fillText(
                        "✦ Wishing Board ✦",
                        (board_rect["x0"] + board_rect["x1"]) * 0.5,
                        board_rect["y0"] - 12.0,
                    )
                    ctx.shadowBlur = 0.0

                bw, bh = 236.0, 42.0
                bx, by = (W - bw) * 0.5, H - 64.0
                btn_rect["x0"], btn_rect["y0"] = bx, by
                btn_rect["x1"], btn_rect["y1"] = bx + bw, by + bh

                draw_round_rect(ctx, bx, by, bw, bh, 21.0)
                if st["hover_btn"]:
                    ctx.fillStyle = "rgba(28, 52, 98, 0.86)"
                    ctx.strokeStyle = "rgba(255, 234, 152, 0.96)"
                    ctx.shadowColor = "rgba(255, 214, 102, 0.55)"
                    ctx.shadowBlur = 18.0
                else:
                    ctx.fillStyle = "rgba(10, 22, 48, 0.74)"
                    ctx.strokeStyle = "rgba(255, 220, 128, 0.68)"
                    ctx.shadowColor = "rgba(0, 0, 0, 0.4)"
                    ctx.shadowBlur = 12.0
                ctx.fill()
                ctx.lineWidth = 1.4
                ctx.stroke()
                ctx.shadowBlur = 0.0

                ctx.font = '600 16px "Cormorant Garamond", Georgia, serif'
                ctx.fillStyle = "#fff5cc"
                ctx.fillText(f"✦  Make a Wish ({len(wishes)})  ✦", W * 0.5, by + bh * 0.5 + 0.5)

                if st["hint_timer"] > 0.0:
                    ha = clamp(st["hint_timer"] * 0.5, 0.0, 0.65)
                    ctx.font = 'italic 500 13px "Cormorant Garamond", Georgia, serif'
                    ctx.fillStyle = f"rgba(205, 226, 250, {ha:.2f})"
                    ctx.fillText(
                        "Move gently to explore  •  Click sky for sparkles  •  Tap golden stars to read wishes",
                        W * 0.5,
                        H - 14.0,
                    )

                if toast["timer"] > 0.0:
                    toast["timer"] -= dt
                    ta = clamp(toast["timer"], 0.0, 1.0)
                    ctx.globalAlpha = ta
                    ctx.font = 'italic 600 17px "Cormorant Garamond", Georgia, serif'
                    tw = clamp(ctx.measureText("✦  " + toast["text"] + "  ✦").width + 44.0, 230.0, W * 0.88)
                    tx_b, ty_b = (W - tw) * 0.5, 92.0
                    draw_round_rect(ctx, tx_b, ty_b, tw, 38.0, 19.0)
                    ctx.fillStyle = "rgba(10, 24, 54, 0.90)"
                    ctx.fill()
                    ctx.strokeStyle = "rgba(255, 226, 138, 0.82)"
                    ctx.lineWidth = 1.3
                    ctx.stroke()
                    ctx.fillStyle = "#fff7d9"
                    ctx.fillText("✦  " + toast["text"] + "  ✦", W * 0.5, ty_b + 19.5)
                    ctx.globalAlpha = 1.0

            window.requestAnimationFrame(frame_proxy)
        except BaseException:
            show_error(traceback.format_exc())

    resize()
    remove_boot_msg()
    window.addEventListener("resize", keep_proxy(resize))
    window.addEventListener("pointermove", keep_proxy(on_pointer_move))
    document.addEventListener("pointerleave", keep_proxy(on_pointer_leave))
    window.addEventListener("blur", keep_proxy(on_pointer_leave))
    canvas.addEventListener("click", keep_proxy(on_click))
    window.addEventListener("keydown", keep_proxy(on_keydown))
    frame_proxy = keep_proxy(frame)
    window.requestAnimationFrame(frame_proxy)


try:
    main()
except BaseException:
    show_error(traceback.format_exc())
