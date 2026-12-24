import json
import math
import random
import traceback
from pyscript import document, window
from pyscript.ffi import create_proxy, is_none

# --- Edit your greeting here ---
TITLE_TEXT = "Merry Christmas"
SUBTITLE_TEXT = "A winter wonderland made of Python & math"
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
            document.fonts.load('56px "Great Vibes"')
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
        """Pre-render twilight nebula sky, winter moon, snow-capped mountains, and pine ridge."""
        W, H, dpr = view["W"], view["H"], view["dpr"]
        bg_canvas.width = int(W * dpr)
        bg_canvas.height = int(H * dpr)
        bg_ctx.setTransform(dpr, 0, 0, dpr, 0, 0)

        # 1. Deep sapphire-to-glacier night sky gradient
        sky = bg_ctx.createLinearGradient(0.0, 0.0, 0.0, H)
        sky.addColorStop(0.0, "#02040e")
        sky.addColorStop(0.28, "#050f28")
        sky.addColorStop(0.56, "#0b2042")
        sky.addColorStop(0.76, "#14335b")
        sky.addColorStop(0.90, "#0e223f")
        sky.addColorStop(1.0, "#060e20")
        bg_ctx.fillStyle = sky
        bg_ctx.fillRect(0.0, 0.0, W, H)

        # 2. Soft cosmic nebula washes
        nebulae = [
            (W * 0.22, H * 0.24, max(W, H) * 0.34, "rgba(52, 184, 168, 0.08)"),
            (W * 0.74, H * 0.20, max(W, H) * 0.32, "rgba(124, 92, 220, 0.10)"),
            (W * 0.50, H * 0.72, max(W, H) * 0.44, "rgba(92, 178, 248, 0.07)"),
        ]
        for nx, ny, nr, col in nebulae:
            ng = bg_ctx.createRadialGradient(nx, ny, 0.0, nx, ny, nr)
            ng.addColorStop(0.0, col)
            ng.addColorStop(1.0, "rgba(0,0,0,0.0)")
            bg_ctx.fillStyle = ng
            bg_ctx.fillRect(0.0, 0.0, W, H)

        # 3. Winter Moon with ice-ring corona, diagonal rays & craters
        mx, my = W * 0.82, H * 0.17
        mr = clamp(min(W, H) * 0.046, 22.0, 44.0)

        outer_halo = bg_ctx.createRadialGradient(mx, my, mr * 0.4, mx, my, mr * 5.2)
        outer_halo.addColorStop(0.0, "rgba(255, 248, 224, 0.45)")
        outer_halo.addColorStop(0.24, "rgba(218, 232, 255, 0.18)")
        outer_halo.addColorStop(0.55, "rgba(140, 185, 255, 0.06)")
        outer_halo.addColorStop(1.0, "rgba(140, 185, 255, 0.0)")
        bg_ctx.fillStyle = outer_halo
        bg_ctx.beginPath()
        bg_ctx.arc(mx, my, mr * 5.2, 0.0, TWO_PI)
        bg_ctx.fill()

        bg_ctx.save()
        beam = bg_ctx.createLinearGradient(mx, my, W * 0.48, H * 0.78)
        beam.addColorStop(0.0, "rgba(225, 240, 255, 0.07)")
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

        # 5. Soft valley mist glow hovering above the distant pine line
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

    # --- Two-Tier Sprite Libraries ---
    # Tier 1: Solid shaded spheres ('source-over' normal blending) so tree foliage, Santa,
    #         snowman, and gifts stay rich, deep, and razor-sharp — zero blinding whiteout!
    def make_shaded_orb(r, g, b, hi_rgb=None, sh_rgb=None, size=24):
        c = document.createElement("canvas")
        c.width = size
        c.height = size
        sctx = c.getContext("2d")
        half = size * 0.5
        if hi_rgb is None:
            hi_rgb = (
                min(255, int(r + (255 - r) * 0.34)),
                min(255, int(g + (255 - g) * 0.34)),
                min(255, int(b + (255 - b) * 0.34)),
            )
        if sh_rgb is None:
            sh_rgb = (max(0, int(r * 0.58)), max(0, int(g * 0.58)), max(0, int(b * 0.58)))
        grad = sctx.createRadialGradient(half * 0.72, half * 0.68, size * 0.04, half, half, half * 0.92)
        grad.addColorStop(0.0, f"rgba({hi_rgb[0]},{hi_rgb[1]},{hi_rgb[2]},1.0)")
        grad.addColorStop(0.60, f"rgba({r},{g},{b},0.97)")
        grad.addColorStop(0.86, f"rgba({sh_rgb[0]},{sh_rgb[1]},{sh_rgb[2]},0.90)")
        grad.addColorStop(1.0, f"rgba({sh_rgb[0]},{sh_rgb[1]},{sh_rgb[2]},0.0)")
        sctx.fillStyle = grad
        sctx.fillRect(0, 0, size, size)
        return c

    # Crisp icy crystal bead for snow & intro snowflake (luminous, never muddy grey!)
    def make_ice_orb(r, g, b, rim_r, rim_g, rim_b, size=24):
        c = document.createElement("canvas")
        c.width = size
        c.height = size
        sctx = c.getContext("2d")
        half = size * 0.5
        grad = sctx.createRadialGradient(half * 0.85, half * 0.80, size * 0.05, half, half, half * 0.92)
        grad.addColorStop(0.0, "rgba(255,255,255,1.0)")
        grad.addColorStop(0.55, f"rgba({r},{g},{b},0.95)")
        grad.addColorStop(0.86, f"rgba({rim_r},{rim_g},{rim_b},0.72)")
        grad.addColorStop(1.0, f"rgba({rim_r},{rim_g},{rim_b},0.0)")
        sctx.fillStyle = grad
        sctx.fillRect(0, 0, size, size)
        return c

    # Tier 2: Luminous glow sprites ('lighter' additive blending) reserved strictly for
    #         sparse ornaments, star topper, fairy lights, wish meteors, fireflies & bursts.
    def make_glow_sprite(r, g, b, size=32):
        c = document.createElement("canvas")
        c.width = size
        c.height = size
        sctx = c.getContext("2d")
        half = size * 0.5
        grad = sctx.createRadialGradient(half, half, 0.0, half, half, half)
        grad.addColorStop(0.0, "rgba(255,255,255,0.94)")
        grad.addColorStop(0.24, f"rgba({r},{g},{b},0.84)")
        grad.addColorStop(0.55, f"rgba({r},{g},{b},0.22)")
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
        grad.addColorStop(0.0, "rgba(255,255,255,0.95)")
        grad.addColorStop(0.28, "rgba(255,234,158,0.75)")
        grad.addColorStop(1.0, "rgba(255,214,92,0.0)")
        sctx.fillStyle = grad
        sctx.fillRect(0, 0, size, size)
        sctx.fillStyle = "rgba(255,252,232,0.92)"
        for vertical in (False, True):
            sctx.beginPath()
            if not vertical:
                sctx.moveTo(0.0, half)
                sctx.quadraticCurveTo(half, half * 0.90, size, half)
                sctx.quadraticCurveTo(half, half * 1.10, 0.0, half)
            else:
                sctx.moveTo(half, 0.0)
                sctx.quadraticCurveTo(half * 0.90, half, half, size)
                sctx.quadraticCurveTo(half * 1.10, half, half, 0.0)
            sctx.closePath()
            sctx.fill()
        return c

    # Matte structural palette (indices 0..14)
    matte_sprites = [
        make_ice_orb(234, 245, 255, 178, 214, 246),                                # 0: crisp glacier snow white
        make_shaded_orb(15, 108, 56),                                              # 1: deep evergreen pine
        make_shaded_orb(236, 190, 58),                                             # 2: satin gold
        make_shaded_orb(212, 26, 48),                                              # 3: velvet Santa crimson
        make_ice_orb(152, 214, 252, 88, 168, 232),                                 # 4: sparkling ice blue
        make_shaded_orb(244, 134, 42),                                             # 5: carrot orange
        make_shaded_orb(116, 72, 38),                                              # 6: dark cedar trunk
        make_shaded_orb(28, 152, 80),                                              # 7: sunlit pine green
        make_shaded_orb(234, 132, 180),                                            # 8: rose ribbon pink
        make_shaded_orb(255, 208, 178),                                            # 9: Santa warm peach skin
        make_shaded_orb(36, 44, 68, hi_rgb=(110, 128, 168), sh_rgb=(16, 20, 34)),  # 10: boots/belt/hat slate
        make_shaded_orb(184, 122, 62),                                             # 11: burlap toy sack
        make_shaded_orb(42, 142, 218),                                             # 12: sapphire gift blue
        make_shaded_orb(148, 16, 36),                                              # 13: deep shaded crimson
        make_shaded_orb(252, 134, 148),                                            # 14: rosy cheek pink
    ]

    # Additive glow palette (indices 0..6)
    glow_sprites = [
        make_glow_sprite(255, 255, 255),  # 0: diamond white
        make_glow_sprite(255, 214, 88),   # 1: warm gold light
        make_glow_sprite(255, 76, 112),   # 2: ruby ornament light
        make_glow_sprite(108, 218, 255),  # 3: ice blue light
        make_glow_sprite(255, 168, 212),  # 4: rose fairy light
        make_glow_sprite(255, 168, 68),   # 5: amber candlelight
        make_flare_sprite(48),            # 6: 4-point diamond flare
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
            random.random() < 0.08,
        )
        for _ in range(180)
    ]
    shooting_stars = []

    # --- Main 3D Particle Arrays ---
    px, py, pz = [], [], []
    vx, vy, vz = [], [], []
    tx, ty, tz = [], [], []
    sp, sz, ph = [], [], []
    role = []     # 0=solid, 1=scarf, 2=base_ring, 3=light_ornament, 4=star_core, 5=santa_wave, 6=santa_pom
    glow_id = []  # -1 = pure matte solid, 0..6 = sparse additive glow index

    def add_particle(wx, wy, wz, matte_idx, size, p_role=0, g_id=-1):
        px.append(0.0)
        py.append(0.0)
        pz.append(0.0)
        vx.append(0.0)
        vy.append(0.0)
        vz.append(0.0)
        tx.append(wx)
        ty.append(wy)
        tz.append(wz)
        sp.append(matte_idx)
        sz.append(size)
        ph.append(rand(0.0, TWO_PI))
        role.append(p_role)
        glow_id.append(g_id)

    def add_sphere(cx_s, cy_s, cz_s, rx_s, ry_s, rz_s, cnt, m_idx, p_sz, p_role=0, color_fn=None):
        for i in range(cnt):
            yy = 1.0 - (2.0 * (i + 0.5)) / float(cnt)
            rr = math.sqrt(max(0.0, 1.0 - yy * yy))
            theta = i * GOLDEN_ANGLE
            lx, ly, lz = math.cos(theta) * rr, yy, math.sin(theta) * rr
            col = color_fn(lx, ly, lz) if color_fn else m_idx
            add_particle(cx_s + lx * rx_s, cy_s + ly * ry_s, cz_s + lz * rz_s, col, p_sz, p_role)

    # ==============================================================
    # 1. TALLER, LUSH, CRYSTAL-CLEAR CHRISTMAS TREE (centered x=0.0)
    # ==============================================================
    tree_x = 0.0
    tree_base = -1.52
    tree_h = 4.02

    # Rich cedar trunk (65)
    for _ in range(65):
        a = rand(0.0, TWO_PI)
        r = 0.16 * math.sqrt(rand(0.45, 1.0))
        add_particle(
            tree_x + math.cos(a) * r,
            tree_base - 0.14 + rand(0.0, 0.56),
            math.sin(a) * r,
            6,
            rand(0.068, 0.092),
        )

    # Layered evergreen pine boughs with crisp depth shading & frosted snow rims (1,180)
    num_tiers = 9
    for i in range(1180):
        u = i / 1180.0
        ang = i * GOLDEN_ANGLE * 5.0
        tier_pos = (u * num_tiers) % 1.0
        tier_flare = 0.62 + 0.46 * (tier_pos ** 0.72)
        radial_base = (0.04 + (u ** 0.92) * 1.32) * tier_flare
        shell = 0.72 + 0.28 * (random.random() ** 0.52)
        r = radial_base * shell
        y = tree_base + 0.30 + tree_h * (1.0 - u) - 0.045 * (tier_pos ** 1.6)
        wx = tree_x + math.cos(ang) * r
        wz = math.sin(ang) * r

        if tier_pos > 0.77 and shell > 0.92 and random.random() < 0.62:
            add_particle(wx, y + 0.015, wz, 0, rand(0.056, 0.078))
        elif shell < 0.85:
            add_particle(wx, y, wz, 1, rand(0.074, 0.100))
        else:
            add_particle(wx, y, wz, 7, rand(0.066, 0.092))

    # Delicate gold & rose bead garlands (112)
    for strand in range(2):
        s_mat = 2 if strand == 0 else 8
        s_glow = 1 if strand == 0 else 4
        for i in range(56):
            u = 0.05 + (i / 56.0) * 0.91
            ang = (u * TWO_PI * 6.0) * (1.0 if strand == 0 else -1.0) + strand * math.pi
            tier_pos = (u * num_tiers) % 1.0
            r = (0.06 + (u ** 0.92) * 1.33) * (0.65 + 0.45 * (tier_pos ** 0.72)) + 0.045
            y = tree_base + 0.30 + tree_h * (1.0 - u) - 0.03
            is_twinkle = (i % 7 == 0)
            add_particle(
                tree_x + math.cos(ang) * r,
                y,
                math.sin(ang) * r,
                s_mat,
                rand(0.048, 0.062),
                3 if is_twinkle else 0,
                s_glow if is_twinkle else -1,
            )

    # Restrained, evenly spaced jewel ornaments (80 distinct baubles — zero haze!)
    bauble_palette = ((3, 2), (2, 1), (12, 3), (8, 4), (5, 5))
    for i in range(80):
        u = 0.08 + (i / 80.0) * 0.86
        ang = i * GOLDEN_ANGLE * 3.0 + 0.6
        tier_pos = (u * num_tiers) % 1.0
        r = (0.06 + (u ** 0.92) * 1.33) * (0.65 + 0.45 * (tier_pos ** 0.72)) + 0.055
        y = tree_base + 0.30 + tree_h * (1.0 - u)
        m_id, g_id = bauble_palette[i % len(bauble_palette)]
        add_particle(tree_x + math.cos(ang) * r, y, math.sin(ang) * r, m_id, rand(0.068, 0.084), 3, g_id)

    # Radiant 5-point Star of Bethlehem topper perched cleanly above peak (72)
    star_y = tree_base + 0.30 + tree_h + 0.24
    for i in range(66):
        edge = i % 10
        frac = random.random()
        a0 = math.pi * 0.5 + edge * (math.pi / 5.0)
        a1 = math.pi * 0.5 + (edge + 1) * (math.pi / 5.0)
        r0 = 0.36 if edge % 2 == 0 else 0.14
        r1 = 0.14 if edge % 2 == 0 else 0.36
        sx_t = tree_x + (math.cos(a0) * r0) * (1.0 - frac) + (math.cos(a1) * r1) * frac
        sy_t = star_y + (math.sin(a0) * r0) * (1.0 - frac) + (math.sin(a1) * r1) * frac
        add_particle(sx_t, sy_t, rand(-0.025, 0.025), 2, rand(0.062, 0.080), 4, 1 if i % 4 == 0 else -1)
    for _ in range(6):
        add_particle(tree_x + rand(-0.03, 0.03), star_y + rand(-0.03, 0.03), 0.0, 2, 0.086, 4, 6)

    # Wrapped gift boxes nestled beneath the tall tree (144)
    gifts = [
        (tree_x - 0.68, tree_base + 0.16, -0.64, 0.22, 3, 2),
        (tree_x + 0.62, tree_base + 0.13, -0.60, 0.19, 12, 0),
        (tree_x - 0.08, tree_base + 0.11, -0.84, 0.17, 8, 2),
    ]
    for gcx, gcy, gcz, gs, box_col, rib_col in gifts:
        for _ in range(24):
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
            add_particle(gcx + gx_p, gcy + gy_p, gcz + gz_p, box_col, 0.064)
        for k in range(12):
            u = (k / 11.0) * 2.0 - 1.0
            add_particle(gcx + u * gs, gcy + gs + 0.02, gcz, rib_col, 0.056)
            add_particle(gcx, gcy + gs + 0.02, gcz + u * gs, rib_col, 0.056)

    # Gentle orbiting stardust ring around tree base (56)
    for i in range(56):
        ang = (i / 56.0) * TWO_PI
        rad = 1.56 + 0.10 * math.sin(ang * 3.0)
        ry = tree_base + 0.03 + math.sin(ang * 2.0) * 0.07
        add_particle(
            tree_x + math.cos(ang) * rad,
            ry,
            math.sin(ang) * rad,
            2 if i % 2 == 0 else 4,
            rand(0.036, 0.052),
            2,
            1 if i % 4 == 0 else (3 if i % 4 == 2 else -1),
        )

    # ==============================================================
    # 2. SANTA CLAUS (left side of clearing, x=-2.28)
    # ==============================================================
    sa_x, sa_z = -2.28, 0.28

    # Slate-charcoal boots, white fur cuffs & crimson trouser legs
    for side in (-1.0, 1.0):
        bx_s = sa_x + side * 0.20
        add_sphere(bx_s, tree_base + 0.11, sa_z - 0.06, 0.13, 0.10, 0.18, 22, 10, 0.068)
        for k in range(12):
            a = (k / 12.0) * TWO_PI
            add_particle(bx_s + math.cos(a) * 0.12, tree_base + 0.23, sa_z + math.sin(a) * 0.12, 0, 0.062)
        add_sphere(bx_s, tree_base + 0.39, sa_z, 0.13, 0.16, 0.13, 24, 13, 0.068)

    # Jolly plump velvet red coat torso
    add_sphere(
        sa_x,
        tree_base + 0.88,
        sa_z,
        0.47,
        0.44,
        0.44,
        150,
        3,
        0.076,
        color_fn=lambda lx, ly, lz: 13 if ly < -0.52 else 3,
    )

    # Fluffy white fur coat hem trim
    for k in range(32):
        a = (k / 32.0) * TWO_PI
        add_particle(sa_x + math.cos(a) * 0.48, tree_base + 0.56, sa_z + math.sin(a) * 0.45, 0, 0.076)

    # Vertical white fur trim down the center front
    for k in range(12):
        u = k / 11.0
        yy = tree_base + 0.58 + u * 0.64
        bulge = 0.45 + 0.06 * math.sin(u * math.pi)
        add_particle(sa_x, yy, sa_z - bulge, 0, 0.068)

    # Wide dark leather belt + gleaming golden front buckle
    belt_y = tree_base + 0.82
    for k in range(36):
        a = (k / 36.0) * TWO_PI
        if abs(math.cos(a)) < 0.22 and math.sin(a) < -0.8:
            continue
        add_particle(sa_x + math.cos(a) * 0.50, belt_y, sa_z + math.sin(a) * 0.47, 10, 0.068)
    for bx_o in (-0.09, -0.03, 0.03, 0.09):
        for by_o in (-0.06, 0.06):
            add_particle(sa_x + bx_o, belt_y + by_o, sa_z - 0.50, 2, 0.058, 0, 1)
    for by_o in (-0.02, 0.02):
        add_particle(sa_x - 0.09, belt_y + by_o, sa_z - 0.50, 2, 0.058)
        add_particle(sa_x + 0.09, belt_y + by_o, sa_z - 0.50, 2, 0.058)

    # Inner waving arm (role=5) & outer arm holding toy sack
    sh_y = tree_base + 1.15
    for k in range(14):
        u = k / 13.0
        ax = sa_x + 0.42 + u * 0.24
        ay = sh_y + u * 0.34
        add_particle(ax, ay, sa_z - 0.06, 3, 0.078, 5)
    add_particle(sa_x + 0.65, sh_y + 0.33, sa_z - 0.06, 0, 0.084, 5)
    add_sphere(sa_x + 0.70, sh_y + 0.44, sa_z - 0.06, 0.09, 0.11, 0.08, 12, 10, 0.062, 5)

    for k in range(12):
        u = k / 11.0
        ax = sa_x - 0.40 - u * 0.20
        ay = sh_y - u * 0.28
        add_particle(ax, ay, sa_z - 0.04, 3, 0.074)
    add_particle(sa_x - 0.59, sh_y - 0.27, sa_z - 0.04, 0, 0.078)
    add_sphere(sa_x - 0.63, sh_y - 0.32, sa_z - 0.06, 0.08, 0.09, 0.08, 10, 10, 0.058)

    # Plump burlap toy sack beside Santa's outer side
    sack_x, sack_y, sack_z = sa_x - 0.58, tree_base + 0.36, sa_z + 0.10
    add_sphere(sack_x, sack_y, sack_z, 0.28, 0.33, 0.24, 56, 11, 0.070)
    for k in range(14):
        a = (k / 14.0) * TWO_PI
        add_particle(sack_x + math.cos(a) * 0.12, sack_y + 0.32, sack_z + math.sin(a) * 0.12, 2, 0.050)
    add_sphere(sack_x - 0.08, sack_y + 0.42, sack_z, 0.08, 0.09, 0.08, 8, 12, 0.054)
    add_sphere(sack_x + 0.07, sack_y + 0.44, sack_z - 0.04, 0.07, 0.10, 0.07, 8, 3, 0.054)

    # Warm peach head, twinkling eyes, rosy cheeks & cheerful nose
    sa_head_y = tree_base + 1.48
    add_sphere(sa_x, sa_head_y, sa_z, 0.26, 0.25, 0.24, 62, 9, 0.068)
    add_particle(sa_x - 0.085, sa_head_y + 0.06, sa_z - 0.25, 10, 0.054)
    add_particle(sa_x + 0.085, sa_head_y + 0.06, sa_z - 0.25, 10, 0.054)
    add_particle(sa_x - 0.145, sa_head_y - 0.01, sa_z - 0.23, 14, 0.062)
    add_particle(sa_x + 0.145, sa_head_y - 0.01, sa_z - 0.23, 14, 0.062)
    add_particle(sa_x, sa_head_y + 0.01, sa_z - 0.28, 3, 0.060)

    # Full fluffy snow-white beard & curly mustache
    add_sphere(sa_x, sa_head_y - 0.19, sa_z - 0.17, 0.26, 0.23, 0.18, 52, 0, 0.074)
    add_sphere(sa_x, sa_head_y - 0.36, sa_z - 0.21, 0.18, 0.16, 0.13, 28, 0, 0.072)
    for sx_m in (-1.0, 1.0):
        add_particle(sa_x + sx_m * 0.06, sa_head_y - 0.05, sa_z - 0.27, 0, 0.060)
        add_particle(sa_x + sx_m * 0.12, sa_head_y - 0.07, sa_z - 0.25, 0, 0.056)

    # Iconic drooping red Santa hat with white fur brim & swaying white pom-pom
    sa_hat_y = sa_head_y + 0.19
    for k in range(28):
        a = (k / 28.0) * TWO_PI
        add_particle(sa_x + math.cos(a) * 0.27, sa_hat_y, sa_z + math.sin(a) * 0.25, 0, 0.074)
    for layer in range(10):
        u = layer / 9.0
        rad = 0.23 * (1.0 - 0.78 * u)
        cx_h = sa_x - (u ** 1.7) * 0.32
        cy_h = sa_hat_y + 0.05 + u * 0.32 - (u ** 2.6) * 0.22
        cz_h = sa_z + u * 0.08
        cnt_h = max(6, int(18 * (1.0 - 0.65 * u)))
        for k in range(cnt_h):
            a = (k / float(cnt_h)) * TWO_PI
            add_particle(cx_h + math.cos(a) * rad, cy_h, cz_h + math.sin(a) * rad, 3, 0.066)
    add_sphere(sa_x - 0.34, sa_hat_y + 0.13, sa_z + 0.09, 0.09, 0.09, 0.09, 14, 0, 0.064, 6)

    # ==============================================================
    # 3. ENCHANTED SNOWMAN (balanced opposite Santa on the right!)
    # ==============================================================
    sm_x, sm_z = 2.24, 0.28
    for cy_s, sr, cnt in (
        (tree_base + 0.44, 0.50, 120),
        (tree_base + 1.10, 0.36, 94),
        (tree_base + 1.60, 0.25, 74),
    ):
        add_sphere(
            sm_x,
            cy_s,
            sm_z,
            sr,
            sr,
            sr,
            cnt,
            0,
            0.070,
            color_fn=lambda lx, ly, lz: 4 if ly < -0.45 else 0,
        )

    head_y, torso_y = tree_base + 1.60, tree_base + 1.10
    for by in (torso_y + 0.12, torso_y, torso_y - 0.12):
        add_particle(sm_x, by, sm_z - 0.37, 10, 0.068)
    add_particle(sm_x - 0.085, head_y + 0.06, sm_z - 0.25, 10, 0.056)
    add_particle(sm_x + 0.085, head_y + 0.06, sm_z - 0.25, 10, 0.056)
    for k in range(5):
        a = math.pi * (0.24 + k * 0.13)
        add_particle(sm_x + math.cos(a) * 0.10, head_y - 0.03 - math.sin(a) * 0.065, sm_z - 0.25, 10, 0.038)
    for k in range(12):
        u = k / 12.0
        nr = (1.0 - u) * 0.052
        na = k * GOLDEN_ANGLE
        add_particle(sm_x + math.cos(na) * nr, head_y + math.sin(na) * nr, sm_z - 0.23 - u * 0.27, 5, 0.054)
    for side in (-1.0, 1.0):
        ang = 0.44 if side > 0 else math.pi - 0.44
        for k in range(10):
            u = k / 9.0
            add_particle(sm_x + side * 0.32 + math.cos(ang) * u * 0.44, torso_y + 0.08 + math.sin(ang) * u * 0.40, sm_z, 6, 0.048)
    neck_y = tree_base + 1.37
    for i in range(30):
        a = (i / 30.0) * TWO_PI
        add_particle(sm_x + math.cos(a) * 0.28, neck_y, sm_z + math.sin(a) * 0.28, 3, 0.068)
    for i in range(14):
        u = i / 14.0
        add_particle(sm_x + 0.23 + u * 0.36, neck_y - u * 0.22, sm_z - 0.12, 3, 0.064, 1)
    hat_y = head_y + 0.21
    for i in range(26):
        a = (i / 26.0) * TWO_PI
        add_particle(sm_x + math.cos(a) * 0.30, hat_y, sm_z + math.sin(a) * 0.30, 10, 0.058)
    for i in range(18):
        a = (i / 18.0) * TWO_PI
        add_particle(sm_x + math.cos(a) * 0.19, hat_y + 0.05, sm_z + math.sin(a) * 0.19, 3, 0.060)
    for i in range(28):
        a = (i / 28.0) * TWO_PI * 2.0
        add_particle(sm_x + math.cos(a) * 0.18, hat_y + 0.08 + (i / 28.0) * 0.34, sm_z + math.sin(a) * 0.18, 10, 0.056)

    # ==============================================================
    # 4. SHIMMERING SNOWY CLEARING (260)
    # ==============================================================
    for _ in range(260):
        gx_w = rand(-3.9, 3.9)
        gz_w = rand(-2.5, 2.7)
        gy_w = tree_base - 0.08 + 0.14 * math.sin(gx_w * 0.85) + 0.09 * math.cos(gz_w * 1.1)
        col = 4 if random.random() < 0.36 else 0
        add_particle(gx_w, gy_w, gz_w, col, rand(0.052, 0.080))

    num_p = len(px)

    # ==============================================================
    # 5. MAP ALL num_p PARTICLES TO ONE GIANT ROTATING 3D SNOWFLAKE
    # ==============================================================
    sf_x = []
    sf_y = []
    sf_z = []
    sf_sp = []
    sf_center_y = 0.25
    sf_radius = 2.08

    flake_segments = []
    for arm in range(6):
        ang = arm * (TWO_PI / 6.0) + math.pi * 0.5
        ca, sa = math.cos(ang), math.sin(ang)
        flake_segments.append((0.0, 0.0, ca * sf_radius, sa * sf_radius, 0.075, 2.4))
        ang_n = (arm + 1) * (TWO_PI / 6.0) + math.pi * 0.5
        r_in = sf_radius * 0.24
        flake_segments.append((ca * r_in, sa * r_in, math.cos(ang_n) * r_in, math.sin(ang_n) * r_in, 0.035, 1.0))
        r_mid = sf_radius * 0.48
        flake_segments.append((ca * r_mid, sa * r_mid, math.cos(ang_n) * r_mid, math.sin(ang_n) * r_mid, 0.030, 0.9))
        for frac, b_len, wt in ((0.36, 0.46, 1.0), (0.60, 0.56, 1.25), (0.80, 0.34, 0.85)):
            bx, by = ca * sf_radius * frac, sa * sf_radius * frac
            bl = sf_radius * b_len * 0.68
            for off in (-math.pi / 3.0, math.pi / 3.0):
                flake_segments.append((bx, by, bx + math.cos(ang + off) * bl, by + math.sin(ang + off) * bl, 0.038, wt))

    seg_weights = [seg[5] for seg in flake_segments]
    total_w = sum(seg_weights)
    seg_cdf = []
    acc = 0.0
    for w in seg_weights:
        acc += w / total_w
        seg_cdf.append(acc)

    def pick_seg(u):
        lo, hi = 0, len(seg_cdf) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if seg_cdf[mid] < u:
                lo = mid + 1
            else:
                hi = mid
        return flake_segments[lo]

    for i in range(num_p):
        if i < 140:
            a = rand(0.0, TWO_PI)
            rr = math.sqrt(random.random()) * 0.24
            fx_s = math.cos(a) * rr
            fy_s = math.sin(a) * rr
            fz_s = rand(-0.07, 0.07) * (1.0 - rr / 0.28)
        else:
            x0, y0, x1, y1, jitter, _ = pick_seg(random.random())
            u_l = random.random()
            fx_s = x0 + (x1 - x0) * u_l + rand(-jitter, jitter)
            fy_s = y0 + (y1 - y0) * u_l + rand(-jitter, jitter)
            fz_s = rand(-0.055, 0.055)
        sf_x.append(fx_s)
        sf_y.append(fy_s)
        sf_z.append(fz_s)
        sf_sp.append(0 if random.random() < 0.62 else 4)
        px[i] = fx_s
        py[i] = fy_s + sf_center_y
        pz[i] = fz_s

    # --- Ambient Falling Snow & Crystal Flakes ---
    snow_x = [random.random() for _ in range(110)]
    snow_y = [random.random() for _ in range(110)]
    snow_z = [rand(0.32, 1.0) for _ in range(110)]
    snow_ph = [rand(0.0, TWO_PI) for _ in range(110)]
    snow_ang = [rand(0.0, TWO_PI) for _ in range(110)]
    snow_spin = [rand(-0.85, 0.85) for _ in range(110)]
    snow_crystal = [random.random() < 0.32 for _ in range(110)]

    fireflies = [
        {
            "x": random.random(),
            "y": rand(0.28, 0.94),
            "spd": rand(0.012, 0.030),
            "ph": rand(0.0, TWO_PI),
            "r": rand(4.0, 8.0),
            "sp": 1 if i % 3 != 0 else 4,
        }
        for i in range(18)
    ]

    # --- State: intro snowflake -> splash -> world ---
    st = {
        "mode": "snowflake",   # "snowflake" -> "splash" -> "world"
        "splash_t": 0.0,
        "sf_rot": 0.0,
        "sf_hover": False,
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
        "shock_r2": 0.0,
        "shock_alpha2": 0.0,
        "shock_x": 0.0,
        "shock_y": 0.0,
        "last_trail_t": 0.0,
        "hint_timer": 10.0,
    }
    sf_hit = {"cx": 640.0, "cy": 360.0, "r": 180.0}

    wish_meteors = []
    wish_stars = []
    sparks = []
    cursor_trail = []
    toast = {"text": "", "timer": 0.0}
    btn_rect = {"x0": 0.0, "y0": 0.0, "x1": 0.0, "y1": 0.0}

    # Pre-allocated painter's sort buffers
    order = list(range(num_p))
    depth_arr = [0.0] * num_p
    scr_x = [0.0] * num_p
    scr_y = [0.0] * num_p
    scr_inv = [0.0] * num_p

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
        fy = 0.15 + (((idx * 0.3819660113) + 0.05) % 0.20)
        wish_stars.append({"fx": fx, "fy": fy, "text": text, "ph": idx * 1.3})

    def explode_particles(strength=5.8):
        for i in range(num_p):
            a = rand(0.0, TWO_PI)
            b = rand(-1.0, 1.0)
            r = math.sqrt(max(0.0, 1.0 - b * b))
            spd = strength * rand(0.32, 1.15)
            vx[i] += math.cos(a) * r * spd
            vy[i] += b * spd
            vz[i] += math.sin(a) * r * spd

    def splash_snowflake():
        """Shatter the single rotating snowflake into thousands of sparkling shards!"""
        st["mode"] = "splash"
        st["splash_t"] = 0.0
        st["shock_x"], st["shock_y"] = sf_hit["cx"], sf_hit["cy"]
        st["shock_r"], st["shock_alpha"] = 18.0, 0.98
        st["shock_r2"], st["shock_alpha2"] = 6.0, 0.85

        for i in range(num_p):
            dx_s = px[i]
            dy_s = py[i] - sf_center_y
            dz_s = pz[i]
            d = math.sqrt(dx_s * dx_s + dy_s * dy_s + dz_s * dz_s) + 0.001
            spd = rand(4.5, 13.5)
            swirl = rand(-3.5, 3.5)
            vx[i] = (dx_s / d) * spd - (dz_s / d) * swirl + rand(-1.2, 1.2)
            vy[i] = (dy_s / d) * spd + rand(-0.6, 2.2)
            vz[i] = (dz_s / d) * spd + (dx_s / d) * swirl + rand(-1.2, 1.2)

        for k in range(380):
            ang = rand(0.0, TWO_PI)
            spd = rand(70.0, 480.0)
            s_idx = 6 if k % 9 == 0 else (0 if k % 3 == 0 else (3 if k % 3 == 1 else 1))
            sparks.append({
                "x": sf_hit["cx"] + rand(-16.0, 16.0),
                "y": sf_hit["cy"] + rand(-16.0, 16.0),
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd,
                "life": 1.0,
                "decay": rand(0.55, 1.25),
                "r": rand(6.0, 14.0) if s_idx == 6 else rand(2.6, 7.2),
                "sp": s_idx,
            })

    def burst_at(mx, my, count=34, primary_sp=1):
        for k in range(count):
            ang = rand(0.0, TWO_PI)
            spd = rand(38.0, 210.0)
            s_idx = 6 if k % 7 == 0 else (primary_sp if random.random() < 0.65 else 0)
            sparks.append({
                "x": mx,
                "y": my,
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd - 20.0,
                "life": 1.0,
                "decay": rand(0.75, 1.55),
                "r": rand(7.0, 14.0) if s_idx == 6 else rand(3.5, 9.0),
                "sp": s_idx,
            })

    def prompt_wish():
        recent = "\n".join("✦ " + w for w in wishes[-4:]) if wishes else "(no wishes yet)"
        try:
            ans = window.prompt(
                f"Make a Christmas Wish ({len(wishes)} saved)\n{recent}\n\nWrite a new Christmas wish:"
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
        p0x = (btn_rect["x0"] + btn_rect["x1"]) * 0.5
        p0y = btn_rect["y0"]
        if p0x <= 0.0:
            p0x, p0y = W * 0.5, H - 64.0
        p2x, p2y = rand(W * 0.14, W * 0.86), rand(H * 0.15, H * 0.34)
        p1x = (p0x + p2x) * 0.5 + rand(-W * 0.16, W * 0.16)
        p1y = min(p0y, p2y) - H * 0.14
        wish_meteors.append({
            "t": 0.0,
            "p0": (p0x, p0y),
            "p1": (p1x, p1y),
            "p2": (p2x, p2y),
            "text": text,
        })
        toast["text"] = "Wish sent to the stars!"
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

        if st["mode"] == "snowflake":
            dx_h = mx - sf_hit["cx"]
            dy_h = my - sf_hit["cy"]
            st["sf_hover"] = (dx_h * dx_h + dy_h * dy_h) <= (sf_hit["r"] * 1.28) ** 2
            canvas.style.cursor = "pointer" if st["sf_hover"] else "default"
        else:
            over_btn = (
                st["mode"] == "world"
                and btn_rect["x0"] <= mx <= btn_rect["x1"]
                and btn_rect["y0"] <= my <= btn_rect["y1"]
            )
            st["hover_btn"] = over_btn
            canvas.style.cursor = "pointer" if over_btn else "default"

        if st["elapsed"] - st["last_trail_t"] > 0.032 and len(cursor_trail) < 34:
            st["last_trail_t"] = st["elapsed"]
            cursor_trail.append({
                "x": mx + rand(-3.0, 3.0),
                "y": my + rand(-3.0, 3.0),
                "vx": rand(-10.0, 10.0),
                "vy": rand(-22.0, -4.0),
                "life": 1.0,
                "r": rand(4.5, 9.5),
                "sp": 6 if random.random() < 0.2 else (1 if random.random() < 0.55 else 3),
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
        st["sf_hover"] = False

    def on_click(evt):
        mx = float(evt.clientX)
        my = float(evt.clientY)
        W, H = view["W"], view["H"]

        if st["mode"] == "snowflake":
            dx_h = mx - sf_hit["cx"]
            dy_h = my - sf_hit["cy"]
            if (dx_h * dx_h + dy_h * dy_h) <= (sf_hit["r"] * 1.45) ** 2:
                splash_snowflake()
            else:
                burst_at(mx, my, 18, 3)
            return

        if st["mode"] == "splash":
            return

        if btn_rect["x0"] <= mx <= btn_rect["x1"] and btn_rect["y0"] <= my <= btn_rect["y1"]:
            prompt_wish()
            return

        for ws in wish_stars:
            dx = mx - ws["fx"] * W
            dy = my - ws["fy"] * H
            if dx * dx + dy * dy < 576.0:
                toast["text"] = ws["text"]
                toast["timer"] = 4.0
                burst_at(ws["fx"] * W, ws["fy"] * H, 24, 1)
                return

        st["shock_x"], st["shock_y"] = mx, my
        st["shock_r"], st["shock_alpha"] = 8.0, 0.55
        burst_at(mx, my, 30, 1)
        explode_particles(1.1)

    def on_keydown(evt):
        k = str(evt.key).lower()
        if st["mode"] == "snowflake" and (k == "enter" or k == " "):
            splash_snowflake()
        elif k == "w" and st["mode"] == "world":
            prompt_wish()
        elif k == " " and st["mode"] == "world":
            explode_particles(4.4)

    def draw_aurora(elapsed, W, H):
        """Soft Northern Lights curtains sweeping gracefully across the upper sky."""
        ctx.save()
        ctx.globalCompositeOperation = "lighter"
        bands = (
            (H * 0.16, 62.0, "rgba(42, 212, 168, 0.10)", "rgba(82, 224, 240, 0.0)", 0.34, 0.0),
            (H * 0.22, 74.0, "rgba(136, 98, 240, 0.09)", "rgba(240, 120, 190, 0.0)", 0.26, 2.1),
            (H * 0.13, 48.0, "rgba(82, 224, 200, 0.08)", "rgba(110, 210, 255, 0.0)", 0.42, 4.3),
        )
        step = max(24.0, W / 34.0)
        for base_y, ribbon_h, col_mid, col_edge, spd, phase in bands:
            grad = ctx.createLinearGradient(0.0, base_y - ribbon_h - 48.0, 0.0, base_y + 48.0)
            grad.addColorStop(0.0, col_edge)
            grad.addColorStop(0.45, col_mid)
            grad.addColorStop(0.85, "rgba(46, 220, 190, 0.03)")
            grad.addColorStop(1.0, col_edge)
            ctx.fillStyle = grad
            ctx.beginPath()
            x = 0.0
            pts_top = []
            while x <= W + step:
                wave = (
                    math.sin(x * 0.0042 + elapsed * spd + phase) * 24.0
                    + math.cos(x * 0.0095 - elapsed * (spd * 0.7) + phase) * 12.0
                )
                y_bot = base_y + wave
                if x == 0.0:
                    ctx.moveTo(x, y_bot)
                else:
                    ctx.lineTo(x, y_bot)
                pts_top.append((x, y_bot - ribbon_h - math.sin(x * 0.007 + elapsed * 0.5 + phase) * 16.0))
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
        ctx.shadowColor = "rgba(255, 198, 86, 0.68)"
        ctx.shadowBlur = 16.0
        ctx.fillStyle = grad
        ctx.fillText(text, cx, cy)
        ctx.shadowBlur = 0.0

        ctx.globalCompositeOperation = "lighter"
        fl_r = font_px * (0.26 + 0.07 * math.sin(elapsed * 2.8))
        for side in (-1.0, 1.0):
            fx_d = cx + side * (tw * 0.5 + font_px * 0.52)
            ctx.drawImage(glow_sprites[6], fx_d - fl_r, cy - fl_r, fl_r * 2.0, fl_r * 2.0)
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
            mode = st["mode"]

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
                    fr = br * 5.0 * tw
                    ctx.globalCompositeOperation = "lighter"
                    ctx.drawImage(glow_sprites[6], bx * W - fr, by * H - fr, fr * 2.0, fr * 2.0)
                    ctx.globalCompositeOperation = "source-over"
            ctx.globalAlpha = 1.0

            # 3. Occasional shooting stars
            if random.random() < 0.004 and len(shooting_stars) < 2:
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

            # 5. Camera math
            st["idle_time"] += dt
            if mode == "snowflake":
                spin_spd = 0.85 if st["sf_hover"] else 0.42
                st["sf_rot"] += dt * spin_spd
                st["cam_yaw"] = math.sin(elapsed * 0.45) * 0.18
                st["cam_pitch"] = 0.10 * math.cos(elapsed * 0.38)
                st["yaw_vel"] = 0.0
                st["pitch_vel"] = 0.0
            elif mode == "splash":
                st["splash_t"] += dt
                st["cam_yaw"] *= 0.94 ** (dt * 60.0)
                st["cam_pitch"] = 0.08
                if st["splash_t"] >= 0.72:
                    st["mode"] = "world"
                    mode = "world"
            else:
                lp = 1.0 - math.exp(-dt * 4.2)
                st["smooth_mx"] += (st["raw_mx"] - st["smooth_mx"]) * lp
                st["smooth_my"] += (st["raw_my"] - st["smooth_my"]) * lp
                emx = ease_deadzone(st["smooth_mx"], 0.045)
                emy = ease_deadzone(st["smooth_my"], 0.045)

                idle_blend = clamp((st["idle_time"] - 2.0) * 0.45, 0.0, 1.0)
                st["drift_phase"] += dt * 0.22 * idle_blend
                idle_yaw = math.sin(st["drift_phase"]) * 0.095 * idle_blend

                desired_yaw = emx * 0.68 + idle_yaw
                desired_pitch = clamp(0.085 + emy * 0.24, 0.01, 0.22)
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
                cam_dist = 8.4
                focal = min(W, H) * 0.96
                cy_scr = H * 0.60 if mode != "snowflake" else H * 0.51
            else:
                cam_dist = 9.8
                focal = W * 1.18
                cy_scr = H * 0.58 if mode != "snowflake" else H * 0.50
            cx_scr = W * 0.50

            def project(wx, wy, wz):
                rx = wx * cy - wz * sy
                rz = wx * sy + wz * cy
                ry = wy * cp - rz * sp_ang
                rz2 = wy * sp_ang + rz * cp + cam_dist
                if rz2 < 0.6:
                    return None
                inv = focal / rz2
                return cx_scr + rx * inv, cy_scr - ry * inv, inv

            # 6. Snowflake crystalline wireframe OR subtle world floor pools
            if mode == "snowflake":
                sf_pr = project(0.0, sf_center_y, 0.0)
                if sf_pr is not None:
                    sf_hit["cx"], sf_hit["cy"], sc_f = sf_pr
                    sf_hit["r"] = sf_radius * sc_f
                    halo_r = sf_hit["r"] * (1.28 if st["sf_hover"] else 1.15)
                    ctx.globalCompositeOperation = "lighter"
                    ctx.globalAlpha = 0.25 if st["sf_hover"] else 0.15
                    ctx.drawImage(
                        glow_sprites[3],
                        sf_hit["cx"] - halo_r,
                        sf_hit["cy"] - halo_r,
                        halo_r * 2.0,
                        halo_r * 2.0,
                    )
                    ctx.globalAlpha = 1.0
                    rc_s, rs_s = math.cos(st["sf_rot"]), math.sin(st["sf_rot"])
                    ctx.globalCompositeOperation = "source-over"
                    ctx.strokeStyle = "rgba(218, 245, 255, 0.48)"
                    ctx.lineWidth = 2.1 if st["sf_hover"] else 1.5
                    ctx.lineCap = "round"
                    ctx.beginPath()
                    for x0, y0, x1, y1, _j, _w in flake_segments:
                        p0 = project(x0 * rc_s - y0 * rs_s, x0 * rs_s + y0 * rc_s + sf_center_y, 0.0)
                        p1 = project(x1 * rc_s - y1 * rs_s, x1 * rs_s + y1 * rc_s + sf_center_y, 0.0)
                        if p0 is not None and p1 is not None:
                            ctx.moveTo(p0[0], p0[1])
                            ctx.lineTo(p1[0], p1[1])
                    ctx.stroke()
            elif mode == "world":
                ctx.globalCompositeOperation = "lighter"
                for gx_a, gy_a, gz_a, rad_w, g_idx, alph in (
                    (tree_x, tree_base - 0.10, 0.0, 2.2, 1, 0.13),
                    (tree_x, star_y, 0.0, 1.35, 1, 0.26),
                    (sa_x, tree_base - 0.08, sa_z, 1.25, 5, 0.10),
                    (sm_x, tree_base - 0.08, sm_z, 1.25, 3, 0.12),
                ):
                    pr = project(gx_a, gy_a, gz_a)
                    if pr is not None:
                        sx_a, sy_a, inv_a = pr
                        rr = rad_w * inv_a * 0.55
                        ctx.globalAlpha = alph
                        ctx.drawImage(
                            glow_sprites[g_idx],
                            sx_a - rr,
                            sy_a - rr * (0.65 if gy_a < tree_base else 1.0),
                            rr * 2.0,
                            rr * (1.3 if gy_a < tree_base else 2.0),
                        )
                ctx.globalAlpha = 1.0

            # 7. Simulate & depth-sort ALL 3D particles
            rc_s, rs_s = math.cos(st["sf_rot"]), math.sin(st["sf_rot"])
            ring_cos, ring_sin = math.cos(elapsed * 0.55), math.sin(elapsed * 0.55)
            wave_ang = math.sin(elapsed * 4.2) * 0.14
            pom_dy = math.sin(elapsed * 3.1) * 0.035

            if mode == "snowflake":
                sn_damp = 0.72 ** (dt * 60.0)
                for i in range(num_p):
                    px[i] = sf_x[i] * rc_s - sf_y[i] * rs_s
                    py[i] = sf_x[i] * rs_s + sf_y[i] * rc_s + sf_center_y
                    pz[i] = sf_z[i]
                    vx[i] *= sn_damp
                    vy[i] *= sn_damp
                    vz[i] *= sn_damp
            elif mode == "splash":
                sp_damp = 0.965 ** (dt * 60.0)
                for i in range(num_p):
                    vx[i] *= sp_damp
                    vy[i] = (vy[i] - 1.2 * dt) * sp_damp
                    vz[i] *= sp_damp
                    px[i] += vx[i] * dt
                    py[i] += vy[i] * dt
                    pz[i] += vz[i] * dt
            else:
                stiff = 17.5
                damp_step = 0.84 ** (dt * 60.0)
                for i in range(num_p):
                    r_id = role[i]
                    if r_id == 0 or r_id == 3 or r_id == 4:
                        tgt_x, tgt_y, tgt_z = tx[i], ty[i], tz[i]
                    elif r_id == 1:
                        u_off = clamp((tx[i] - (sm_x + 0.23)) / 0.36, 0.0, 1.0)
                        tgt_x = tx[i]
                        tgt_y = ty[i] + math.sin(elapsed * 4.4 - u_off * 4.8) * 0.055 * u_off
                        tgt_z = tz[i] + math.cos(elapsed * 3.1 - u_off * 3.0) * 0.04 * u_off
                    elif r_id == 2:
                        dx_t = tx[i] - tree_x
                        dz_t = tz[i]
                        tgt_x = tree_x + dx_t * ring_cos - dz_t * ring_sin
                        tgt_y = ty[i] + math.sin(elapsed * 2.2 + ph[i]) * 0.04
                        tgt_z = dx_t * ring_sin + dz_t * ring_cos
                    elif r_id == 5:
                        u_arm = clamp((tx[i] - (sa_x + 0.42)) / 0.32, 0.0, 1.0)
                        tgt_x = tx[i] + math.sin(elapsed * 4.2) * 0.085 * u_arm
                        tgt_y = ty[i] + wave_ang * 0.30 * u_arm
                        tgt_z = tz[i]
                    else:
                        tgt_x = tx[i] + math.cos(elapsed * 2.8) * 0.025
                        tgt_y = ty[i] + pom_dy
                        tgt_z = tz[i]

                    vx[i] = (vx[i] + (tgt_x - px[i]) * stiff * dt) * damp_step
                    vy[i] = (vy[i] + (tgt_y - py[i]) * stiff * dt) * damp_step
                    vz[i] = (vz[i] + (tgt_z - pz[i]) * stiff * dt) * damp_step
                    px[i] += vx[i] * dt
                    py[i] += vy[i] * dt
                    pz[i] += vz[i] * dt

            for i in range(num_p):
                rx = px[i] * cy - pz[i] * sy
                rz = px[i] * sy + pz[i] * cy
                ry = py[i] * cp - rz * sp_ang
                rz2 = py[i] * sp_ang + rz * cp + cam_dist
                depth_arr[i] = rz2
                if rz2 < 0.6:
                    scr_inv[i] = -1.0
                    continue
                inv = focal / rz2
                scr_x[i] = cx_scr + rx * inv
                scr_y[i] = cy_scr - ry * inv
                scr_inv[i] = inv

            # Sort back-to-front so front boughs, baubles, beard & buckle occlude crisply
            order.sort(key=depth_arr.__getitem__, reverse=True)

            # Pass A: Crisp solid/matte 3D particles ('source-over' — zero whiteout haze)
            ctx.globalCompositeOperation = "source-over"
            ctx.globalAlpha = 1.0
            glow_queue = []
            for i in order:
                inv = scr_inv[i]
                if inv < 0.0:
                    continue
                sx = scr_x[i]
                sy_p = scr_y[i]
                if sx < -24.0 or sx > W + 24.0 or sy_p < -24.0 or sy_p > H + 24.0:
                    continue

                if mode == "snowflake" or mode == "splash":
                    tw = 0.85 + 0.25 * math.sin(elapsed * 4.0 + ph[i])
                    r_px = clamp(0.036 * inv * tw, 1.5, 6.2)
                    ctx.drawImage(matte_sprites[sf_sp[i]], sx - r_px, sy_p - r_px, r_px * 2.0, r_px * 2.0)
                    if i % 24 == 0 and tw > 1.0:
                        glow_queue.append((6, sx, sy_p, r_px * 3.2, 0.78))
                else:
                    r_px = clamp(sz[i] * inv, 1.8, 13.0)
                    ctx.drawImage(matte_sprites[sp[i]], sx - r_px, sy_p - r_px, r_px * 2.0, r_px * 2.0)
                    g_id = glow_id[i]
                    if g_id >= 0:
                        tw = 0.55 + 0.45 * math.sin(elapsed * 3.0 + ph[i])
                        if g_id == 6:
                            glow_queue.append((6, sx, sy_p, r_px * 2.5 * (0.7 + 0.5 * tw), 0.75 * tw))
                        else:
                            glow_queue.append((g_id, sx, sy_p, r_px * 2.05, 0.44 * tw))

            # Pass B: Sparse restrained additive glow ONLY on lights, star & sparkles
            if glow_queue:
                ctx.globalCompositeOperation = "lighter"
                for g_id, gx_p, gy_p, gr, ga in glow_queue:
                    ctx.globalAlpha = ga
                    ctx.drawImage(glow_sprites[g_id], gx_p - gr, gy_p - gr, gr * 2.0, gr * 2.0)
                ctx.globalAlpha = 1.0

            # Brief icy flash bloom right at the moment the snowflake shatters
            if mode == "splash" and st["splash_t"] < 0.28:
                fl_a = (1.0 - st["splash_t"] / 0.28) * 0.42
                ctx.globalCompositeOperation = "lighter"
                ctx.globalAlpha = fl_a
                fr_b = sf_hit["r"] * 1.45
                ctx.drawImage(glow_sprites[0], sf_hit["cx"] - fr_b, sf_hit["cy"] - fr_b, fr_b * 2.0, fr_b * 2.0)
                ctx.globalAlpha = 1.0

            # 8. Double crystalline shockwave rings on snowflake splash / sky clicks
            ctx.globalCompositeOperation = "lighter"
            if st["shock_alpha"] > 0.01:
                st["shock_r"] += dt * 560.0
                st["shock_alpha"] *= 0.90 ** (dt * 60.0)
                ctx.strokeStyle = f"rgba(205, 240, 255, {st['shock_alpha']:.2f})"
                ctx.lineWidth = 2.8 * st["shock_alpha"]
                ctx.beginPath()
                ctx.arc(st["shock_x"], st["shock_y"], st["shock_r"], 0.0, TWO_PI)
                ctx.stroke()
            if st["shock_alpha2"] > 0.01:
                st["shock_r2"] += dt * 380.0
                st["shock_alpha2"] *= 0.91 ** (dt * 60.0)
                ctx.strokeStyle = f"rgba(255, 226, 148, {st['shock_alpha2']:.2f})"
                ctx.lineWidth = 2.0 * st["shock_alpha2"]
                ctx.beginPath()
                ctx.arc(st["shock_x"], st["shock_y"], st["shock_r2"], 0.0, TWO_PI)
                ctx.stroke()

            # 9. Permanent golden wish stars in the sky
            if mode == "world":
                for ws in wish_stars:
                    wx_s, wy_s = ws["fx"] * W, ws["fy"] * H
                    pulse = 11.0 + 4.0 * math.sin(elapsed * 2.5 + ws["ph"])
                    ctx.drawImage(glow_sprites[1], wx_s - pulse, wy_s - pulse, pulse * 2.0, pulse * 2.0)
                    fl = pulse * 1.15
                    ctx.drawImage(glow_sprites[6], wx_s - fl, wy_s - fl, fl * 2.0, fl * 2.0)

            # 10. Quadratic Bezier shooting wish meteors (launched right from the Wish button)
            for m in wish_meteors[:]:
                m["t"] += dt * 0.62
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
                    rr = 12.0 - k * 1.1
                    ctx.drawImage(glow_sprites[1], tx_m - rr, ty_m - rr, rr * 2.0, rr * 2.0)
                ctx.drawImage(glow_sprites[6], mx_p - 20.0, my_p - 20.0, 40.0, 40.0)
                if m["t"] >= 1.0:
                    burst_at(p2x, p2y, 40, 1)
                    wish_stars.append({"fx": p2x / W, "fy": p2y / H, "text": m["text"], "ph": rand(0.0, TWO_PI)})
                    wish_meteors.remove(m)

            # 11. Floating warm fireflies rising softly through the snowy clearing
            if mode == "world":
                for ff in fireflies:
                    ff["y"] -= ff["spd"] * dt
                    if ff["y"] < 0.24:
                        ff["y"] = 0.98
                        ff["x"] = random.random()
                    fx_f = (ff["x"] + math.sin(elapsed * 0.9 + ff["ph"]) * 0.025) * W
                    fy_f = ff["y"] * H
                    fp = ff["r"] * (0.60 + 0.35 * math.sin(elapsed * 2.8 + ff["ph"]))
                    ctx.globalAlpha = 0.55
                    ctx.drawImage(glow_sprites[ff["sp"]], fx_f - fp, fy_f - fp, fp * 2.0, fp * 2.0)
                ctx.globalAlpha = 1.0

            # 12. Cursor stardust trail & click/splash bursts
            for ct in cursor_trail[:]:
                ct["life"] -= dt * 1.45
                if ct["life"] <= 0.0:
                    cursor_trail.remove(ct)
                    continue
                ct["x"] += ct["vx"] * dt
                ct["y"] += ct["vy"] * dt
                rr = ct["r"] * ct["life"]
                ctx.globalAlpha = ct["life"] * 0.72
                ctx.drawImage(glow_sprites[ct["sp"]], ct["x"] - rr, ct["y"] - rr, rr * 2.0, rr * 2.0)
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
                ctx.globalAlpha = s["life"]
                ctx.drawImage(glow_sprites[s["sp"]], s["x"] - rr, s["y"] - rr, rr * 2.0, rr * 2.0)
            ctx.globalAlpha = 1.0

            # 13. Parallax Snowfall & Rotating 6-Fold Crystal Snowflakes
            ctx.globalCompositeOperation = "source-over"
            for i in range(len(snow_x)):
                snow_y[i] += (0.040 + 0.072 * snow_z[i]) * dt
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
                alpha_s = 0.28 + 0.50 * snow_z[i]
                if snow_crystal[i]:
                    draw_crystal_flake(fx_p, fy_p, 3.8 + 4.4 * snow_z[i], snow_ang[i], alpha_s)
                else:
                    ctx.fillStyle = f"rgba(240, 248, 255, {alpha_s:.2f})"
                    ctx.beginPath()
                    ctx.arc(fx_p, fy_p, 1.1 + 1.9 * snow_z[i], 0.0, TWO_PI)
                    ctx.fill()

            # 14. Clean Calligraphic Heading & Bottom Wish Button Only
            if mode == "snowflake":
                title_px = int(clamp(W * 0.068, 38.0, 74.0))
                draw_festive_title(TITLE_TEXT, W * 0.5, max(54.0, H * 0.13), title_px, elapsed)
                pulse_a = 0.70 + 0.30 * math.sin(elapsed * 2.4)
                ctx.textAlign = "center"
                ctx.textBaseline = "middle"
                ctx.font = f'italic 500 {int(clamp(W * 0.022, 15.0, 22.0))}px "Cormorant Garamond", Georgia, serif'
                ctx.fillStyle = f"rgba(222, 240, 255, {pulse_a:.2f})"
                ctx.fillText(
                    "✦  Click the snowflake to unleash the magic  ✦",
                    W * 0.5,
                    min(H - 46.0, sf_hit["cy"] + sf_hit["r"] + 36.0),
                )
            elif mode == "world":
                st["hint_timer"] = max(0.0, st["hint_timer"] - dt)
                title_px = int(clamp(W * 0.052, 32.0, 56.0))
                draw_festive_title(TITLE_TEXT, W * 0.5, 42.0, title_px, elapsed)

                ctx.textAlign = "center"
                ctx.textBaseline = "middle"
                ctx.font = 'italic 500 15px "Cormorant Garamond", Georgia, serif'
                ctx.fillStyle = "rgba(214, 232, 255, 0.80)"
                ctx.fillText(SUBTITLE_TEXT, W * 0.5, 74.0)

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
                    ctx.fillStyle = "rgba(10, 22, 48, 0.76)"
                    ctx.strokeStyle = "rgba(255, 220, 128, 0.72)"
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
                    tx_b, ty_b = (W - tw) * 0.5, 96.0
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
